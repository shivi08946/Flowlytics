# Flowlytics project report

## What is built so far

Flowlytics now includes dataset inspection, a PostgreSQL schema, and a
transactional spreadsheet loader. The inspection script uses pandas to report
the workbook's dimensions, columns, missing-value counts, first five rows, and
distinct invoice and cancellation-invoice counts. The loader uses pandas,
openpyxl, and psycopg to load invoice headers before invoice lines, preserving
text identifiers, missing values, signed values, repeated lines, timestamps,
and each source row's Excel row number. It batches line inserts, validates
counts before committing, and refuses to load into non-empty tables.
The read-only replay script fetches and prints the earliest 10 invoice lines
from PostgreSQL.

The inspection measured **541,909 rows**, **8 columns**, **25,900 distinct
invoice numbers**, and **3,836 distinct cancellation invoice numbers**. The
cancellation invoices are **14.81% of distinct invoice numbers**; this is not
the percentage of customer orders cancelled. The loader was run against the
local `flowlytics` database and independently verified **25,900 invoices**,
**541,909 invoice lines**, and **3,836 C-prefixed invoices** in PostgreSQL.
Invoice lines preserve source row numbers from **2 through 541,910**. A second
run refused to load because data was already present and left it unchanged.
The source inspection found one consistent `CustomerID` per invoice, but 43
invoices have multiple timestamps; this is why customer ID is stored with the
invoice and timestamp with each line. PostgreSQL also contains the source's
**1,454 lines without a description**, **10,624 negative-quantity lines**, and
**2 negative-price lines**.

The replay was run against the loaded database. Its first seven events are the
product lines for invoice `536365` at `2010-12-01 08:26:00`; it then prints two
lines for invoice `536366` at `08:28:00`, followed by the first line for
`536367` at `08:34:00`. The SQL orders by `invoice_timestamp`, then
`spreadsheet_row_number`, and applies `LIMIT 10`, so tied timestamps retain
source row order. The script prints each row as it fetches it and opens a
read-only transaction.

See the [dataset profile](dataset-profile.md) for detailed findings, missing
values, dataset source, and credit. The table definitions are in
[`database/schema.sql`](../database/schema.sql), and dependencies are listed in
[`requirements.txt`](../requirements.txt).

The replay command is
`.venv/bin/python -m scripts.replay_transactions`.

## What I learned

Each spreadsheet row is an invoice product line, not necessarily a whole
invoice. Invoice numbers beginning with `C` identify cancellation invoices,
but that count alone cannot identify how many original customer orders were
cancelled. Rows missing `CustomerID` can still support product analysis when
their product, quantity, price, date, and country information is present.

## Next milestone

Extend the first read-only replay into a timed simulator that can emit all
stored invoice-line events at a controlled pace while retaining the same stable
timestamp and source-row ordering.
