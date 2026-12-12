-- Inspection found 25,900 invoices across 541,909 spreadsheet lines.
-- CustomerID is consistent within each invoice, so it belongs on invoices.
-- Since 43 invoices have multiple timestamps, InvoiceDate belongs on each line.
--
-- For deterministic replay, read lines ordered by invoice_timestamp and then
-- spreadsheet_row_number. The original row number breaks timestamp ties and
-- preserves source order for repeated or otherwise identical lines.

CREATE TABLE invoices (
    invoice_no TEXT PRIMARY KEY,
    customer_id TEXT NULL
);

CREATE TABLE invoice_lines (
    invoice_line_id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    spreadsheet_row_number INTEGER NOT NULL UNIQUE,
    invoice_no TEXT NOT NULL REFERENCES invoices (invoice_no),
    stock_code TEXT NOT NULL,
    description TEXT NULL,
    quantity INTEGER NOT NULL,
    unit_price NUMERIC(12, 4) NOT NULL,
    invoice_timestamp TIMESTAMP WITHOUT TIME ZONE NOT NULL,
    country TEXT NOT NULL
);
