# Flowlytics project report

## Completed

The project implements this end-to-end path:

**Excel → Python loader → PostgreSQL → FastAPI → browser replay**

- `scripts/inspect_dataset.py` profiles the workbook and checks invoice-level
  details. The measured dataset has **541,909 lines**, **25,900 distinct
  invoice numbers**, and **3,836 distinct C-prefixed invoice numbers**. The
  cancellation-invoice share is not a count of cancelled customer orders.
- `database/schema.sql` separates invoices from invoice lines. Customer IDs
  are consistent within an invoice, while 43 invoices have multiple line
  timestamps, so timestamps are stored per line.
- `scripts/load_dataset.py` preserves text identifiers, null descriptions and
  customer IDs, signed quantities/prices, and source spreadsheet row numbers.
  It validates the expected source and database counts before committing. It
  refuses to load into non-empty tables and leaves their contents unchanged.
- `scripts/replay_transactions.py` prints the earliest ten lines in historical
  timestamp order, breaking ties by source row number.
- `scripts/dashboard.py` serves a read-only API for the earliest 100 lines
  (with a 1,000-line request cap). `dashboard/index.html` replays the lines
  using their historical time gaps, with adjustable speed, pause, resume, and
  reset controls. Its feed, replay clock, line count, distinct invoice count,
  and net value update as events arrive.

## Verification

The local database contains **25,900 invoices** and **541,909 invoice lines**,
including **3,836 C-prefixed invoices**. The dashboard returned HTTP 200, and
the replay API returned 100 timestamp-ordered rows; requests above its limit
were rejected. The real browser replay was paused after seven lines from one
invoice, showing **£139.12** net value. The screenshot is included in the
[README](../README.md#flowlytics).

For prerequisites and verified setup commands, see [Run locally in the
README](../README.md#run-locally). The measured source fields, missing values,
and dataset credit are in the [dataset profile](dataset-profile.md).

## Future ideas (not implemented)

- Add automated tests for replay scheduling and metric updates.
- Let the dashboard request and replay later portions of the dataset instead
  of only the earliest 100 lines.
- Explore product or customer analytics and demand forecasting as separate,
  validated features.

These are ideas only; the current dashboard does not provide forecasting,
inventory monitoring, or other predictive analytics.
