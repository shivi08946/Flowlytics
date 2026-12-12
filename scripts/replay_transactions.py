import sys

import psycopg


QUERY = """
    SELECT
        invoice_timestamp,
        spreadsheet_row_number,
        invoice_no,
        stock_code,
        quantity,
        unit_price
    FROM invoice_lines
    ORDER BY invoice_timestamp, spreadsheet_row_number
    LIMIT 10
"""


def main() -> int:
    try:
        with psycopg.connect(
            "host=127.0.0.1 port=5432 dbname=flowlytics"
        ) as connection:
            with connection.transaction():
                with connection.cursor() as cursor:
                    cursor.execute("SET TRANSACTION READ ONLY")
                    cursor.execute(QUERY)
                    for (
                        timestamp,
                        spreadsheet_row_number,
                        invoice_no,
                        stock_code,
                        quantity,
                        unit_price,
                    ) in cursor:
                        print(
                            f"{timestamp} | "
                            f"row={spreadsheet_row_number} | "
                            f"invoice={invoice_no} | "
                            f"stock_code={stock_code} | "
                            f"quantity={quantity} | "
                            f"unit_price={unit_price}"
                        )
    except (OSError, psycopg.Error) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
