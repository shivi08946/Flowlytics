# Flowlytics project report

## What is built so far

Flowlytics is at its initial data-inspection stage. The project includes a
Python script that reads the UCI Online Retail spreadsheet with pandas and
reports its dimensions, columns, missing-value counts, first five rows, and
distinct invoice and cancellation-invoice counts. The cancellation check
converts `InvoiceNo` to text before looking for the `C` prefix.

The inspection measured **541,909 rows**, **8 columns**, **25,900 distinct
invoice numbers**, and **3,836 distinct cancellation invoice numbers**. The
cancellation invoices are **14.81% of distinct invoice numbers**; this is not
the percentage of customer orders cancelled. See the [dataset profile](dataset-profile.md)
for the detailed findings, missing values, dataset source, and credit.

## What I learned

Each spreadsheet row is an invoice product line, not necessarily a whole
invoice. Invoice numbers beginning with `C` identify cancellation invoices,
but that count alone cannot identify how many original customer orders were
cancelled. Rows missing `CustomerID` can still support product analysis when
their product, quantity, price, date, and country information is present.

## Next milestone

Design and build a PostgreSQL schema that stores invoices separately from
their product lines, with a clear relationship between each invoice and its
lines. Then load a small sample and verify that the model preserves invoice
numbers—including cancellation prefixes—and line-level product data.
