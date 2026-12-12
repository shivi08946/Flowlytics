from decimal import Decimal
from numbers import Integral, Real
from pathlib import Path
import sys

import pandas as pd
import psycopg


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = PROJECT_ROOT / "data" / "raw" / "Online Retail.xlsx"
BATCH_SIZE = 5_000
EXPECTED_INVOICE_COUNT = 25_900
EXPECTED_LINE_COUNT = 541_909
EXPECTED_CANCELLATION_COUNT = 3_836
EXPECTED_COLUMNS = (
    "InvoiceNo",
    "StockCode",
    "Description",
    "Quantity",
    "InvoiceDate",
    "UnitPrice",
    "CustomerID",
    "Country",
)


def identifier_text(value: object, field: str, *, nullable: bool) -> str | None:
    if value is None or pd.isna(value) or (
        isinstance(value, str) and not value.strip()
    ):
        if nullable:
            return None
        raise ValueError(f"{field} cannot be missing.")

    if isinstance(value, Integral):
        return str(int(value))
    if isinstance(value, Real) and not isinstance(value, bool):
        number = float(value)
        if number.is_integer():
            return str(int(number))
    return str(value)


def read_source() -> tuple[pd.DataFrame, list[tuple[str, str | None]], int]:
    transactions = pd.read_excel(
        DATA_FILE,
        converters={
            "InvoiceNo": lambda value: identifier_text(
                value, "InvoiceNo", nullable=False
            ),
            "StockCode": lambda value: identifier_text(
                value, "StockCode", nullable=False
            ),
            "CustomerID": lambda value: identifier_text(
                value, "CustomerID", nullable=True
            ),
        },
    )
    if tuple(transactions.columns) != EXPECTED_COLUMNS:
        raise ValueError(
            "Unexpected spreadsheet columns: "
            f"{tuple(transactions.columns)!r}"
        )

    invoice_customers: dict[str, str | None] = {}
    for raw_invoice_no, raw_customer_id in zip(
        transactions["InvoiceNo"], transactions["CustomerID"], strict=True
    ):
        invoice_no = identifier_text(
            raw_invoice_no, "InvoiceNo", nullable=False
        )
        customer_id = identifier_text(
            raw_customer_id, "CustomerID", nullable=True
        )
        if invoice_no is None:
            raise ValueError("InvoiceNo cannot be missing.")
        if invoice_no in invoice_customers:
            if invoice_customers[invoice_no] != customer_id:
                raise ValueError(
                    f"Invoice {invoice_no!r} has conflicting CustomerID values."
                )
        else:
            invoice_customers[invoice_no] = customer_id

    cancellation_count = sum(
        invoice_no.startswith("C") for invoice_no in invoice_customers
    )
    source_counts = (
        len(invoice_customers),
        len(transactions),
        cancellation_count,
    )
    expected_counts = (
        EXPECTED_INVOICE_COUNT,
        EXPECTED_LINE_COUNT,
        EXPECTED_CANCELLATION_COUNT,
    )
    if source_counts != expected_counts:
        raise ValueError(
            "Workbook counts do not match the expected source: "
            f"invoices={source_counts[0]}, lines={source_counts[1]}, "
            f"C-prefixed invoices={source_counts[2]}."
        )

    invoice_rows = list(invoice_customers.items())
    return transactions, invoice_rows, cancellation_count


def line_row(
    spreadsheet_row_number: int, values: tuple[object, ...]
) -> tuple[object, ...]:
    (
        raw_invoice_no,
        raw_stock_code,
        description,
        quantity,
        timestamp,
        unit_price,
        _,
        country,
    ) = values
    invoice_no = identifier_text(
        raw_invoice_no, "InvoiceNo", nullable=False
    )
    stock_code = identifier_text(
        raw_stock_code, "StockCode", nullable=False
    )
    if pd.isna(quantity):
        raise ValueError(
            f"Quantity is missing on spreadsheet row {spreadsheet_row_number}."
        )
    integer_quantity = int(quantity)
    if integer_quantity != quantity:
        raise ValueError(
            f"Quantity is not an integer on spreadsheet row "
            f"{spreadsheet_row_number}."
        )
    if pd.isna(timestamp) or pd.isna(unit_price):
        raise ValueError(
            f"Timestamp or unit price is missing on spreadsheet row "
            f"{spreadsheet_row_number}."
        )
    if pd.isna(country):
        raise ValueError(
            f"Country is missing on spreadsheet row {spreadsheet_row_number}."
        )

    decimal_price = Decimal(str(unit_price))
    if not decimal_price.is_finite():
        raise ValueError(
            f"Unit price is not finite on spreadsheet row "
            f"{spreadsheet_row_number}."
        )
    return (
        spreadsheet_row_number,
        invoice_no,
        stock_code,
        None if pd.isna(description) else str(description),
        integer_quantity,
        decimal_price,
        pd.Timestamp(timestamp).to_pydatetime(),
        str(country),
    )


def load_dataset() -> None:
    transactions, invoice_rows, source_cancellation_count = read_source()
    inserted_line_count = 0

    with psycopg.connect(
        "host=127.0.0.1 port=5432 dbname=flowlytics"
    ) as connection:
        with connection.transaction():
            with connection.cursor() as cursor:
                cursor.execute(
                    "LOCK TABLE invoices, invoice_lines "
                    "IN SHARE ROW EXCLUSIVE MODE"
                )
                cursor.execute(
                    "SELECT "
                    "(SELECT count(*) FROM invoices), "
                    "(SELECT count(*) FROM invoice_lines)"
                )
                existing_invoice_count, existing_line_count = cursor.fetchone()
                if existing_invoice_count or existing_line_count:
                    raise RuntimeError(
                        "Refusing to load: flowlytics already contains data "
                        f"(invoices={existing_invoice_count}, "
                        f"invoice_lines={existing_line_count}). "
                        "Existing data was left unchanged."
                    )

                cursor.executemany(
                    "INSERT INTO invoices (invoice_no, customer_id) "
                    "VALUES (%s, %s)",
                    invoice_rows,
                )

                line_insert = (
                    "INSERT INTO invoice_lines "
                    "(spreadsheet_row_number, invoice_no, stock_code, "
                    "description, quantity, unit_price, invoice_timestamp, "
                    "country) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
                )
                line_batch: list[tuple[object, ...]] = []
                for spreadsheet_row_number, values in enumerate(
                    transactions.itertuples(index=False, name=None), start=2
                ):
                    line_batch.append(line_row(spreadsheet_row_number, values))
                    if len(line_batch) == BATCH_SIZE:
                        cursor.executemany(line_insert, line_batch)
                        inserted_line_count += len(line_batch)
                        line_batch.clear()
                if line_batch:
                    cursor.executemany(line_insert, line_batch)
                    inserted_line_count += len(line_batch)

                if inserted_line_count != len(transactions):
                    raise ValueError(
                        "Inserted line count did not match the source; "
                        "rolling back."
                    )

                cursor.execute(
                    "SELECT "
                    "(SELECT count(*) FROM invoices), "
                    "(SELECT count(*) FROM invoice_lines), "
                    "(SELECT count(*) FROM invoices WHERE invoice_no LIKE 'C%')"
                )
                actual_invoice_count, actual_line_count, actual_cancellation_count = (
                    cursor.fetchone()
                )
                expected_counts = (
                    len(invoice_rows),
                    len(transactions),
                    source_cancellation_count,
                )
                actual_counts = (
                    actual_invoice_count,
                    actual_line_count,
                    actual_cancellation_count,
                )
                if actual_counts != expected_counts:
                    raise ValueError(
                        "Database validation failed; rolling back. "
                        f"Expected invoices/lines/C-invoices={expected_counts}, "
                        f"found {actual_counts}."
                    )


def main() -> int:
    try:
        load_dataset()
        with psycopg.connect(
            "host=127.0.0.1 port=5432 dbname=flowlytics"
        ) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT "
                    "(SELECT count(*) FROM invoices), "
                    "(SELECT count(*) FROM invoice_lines), "
                    "(SELECT count(*) FROM invoices WHERE invoice_no LIKE 'C%')"
                )
                invoice_count, line_count, cancellation_count = cursor.fetchone()
        print("Import committed and verified in database flowlytics:")
        print(f"  invoices: {invoice_count}")
        print(f"  invoice_lines: {line_count}")
        print(f"  distinct C-prefixed invoices: {cancellation_count}")
    except (OSError, ValueError, RuntimeError, psycopg.Error) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
