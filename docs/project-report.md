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
The first live dashboard serves a read-only, bounded 100-line API and schedules
those events in the browser according to their historical timestamp gaps. It
orders ties by original spreadsheet row number, starts at 120× speed, and
updates the feed, replay clock, and “this replay” totals only when events
appear. Its controls support speed changes, pause, resume, and reset.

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

The dashboard was run in a browser against the local database. After the first
seven lines appeared, it showed **7 lines**, **1 distinct invoice**, and
**£139.12** net value, with replay clock `2010-12-01 08:26:00`. Pausing held the
count at 7 for 1.2 seconds. Resuming continued from that point and reached 9
lines; the next two source rows share the same historical timestamp, so they
were emitted together. The speed control was changed from 120× to 121× and
restored. Reset cleared the feed, clock, and all totals back to zero. Starting
again after reset showed exactly 7 lines, 1 invoice, and £139.12, confirming
the prior replay was not double-counted. The API served the default 100-row
request and rejected a request above its 1,000-row bound.

See the [dataset profile](dataset-profile.md) for detailed findings, missing
values, dataset source, and credit. The table definitions are in
[`database/schema.sql`](../database/schema.sql), and dependencies are listed in
[`requirements.txt`](../requirements.txt).

The replay command is
`.venv/bin/python -m scripts.replay_transactions`.
Launch the dashboard with
`.venv/bin/python -m uvicorn scripts.dashboard:app --reload` and open
`http://127.0.0.1:8000`.

## What I learned

Each spreadsheet row is an invoice product line, not necessarily a whole
invoice. Invoice numbers beginning with `C` identify cancellation invoices,
but that count alone cannot identify how many original customer orders were
cancelled. Rows missing `CustomerID` can still support product analysis when
their product, quantity, price, date, and country information is present.

## Next milestone

Add focused automated coverage for dashboard replay scheduling and metric
updates, then extend replay beyond the initial 100-line window.
