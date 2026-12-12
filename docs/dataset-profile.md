# Online Retail dataset profile

## Measured overview

The inspection script measured **541,909 rows** and **8 columns** in
`data/raw/Online Retail.xlsx`:

`InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`,
`CustomerID`, and `Country`.

There are **25,900 distinct invoice numbers**. Interpreting `InvoiceNo` as text,
**3,836 distinct invoice numbers start with `C`**, or **14.81% of all distinct
invoice numbers** (3,836 / 25,900).

That percentage describes invoice numbers, not customer orders cancelled. An
invoice number is a transaction identifier, while one invoice can have multiple
line-item rows; a cancellation invoice is not necessarily a one-to-one
representation of a distinct original customer order. This calculation alone
does not identify original orders or count cancelled customer orders.

## Rows and missing values

One row represents a product line on an invoice: the invoice and stock code
identify the transaction and product, while quantity and unit price describe
that line.

Only two columns have missing values:

| Column | Missing values |
|---|---:|
| `Description` | 1,454 |
| `CustomerID` | 135,080 |

A row without `CustomerID` can still be useful for product analysis. It can
still contain a `StockCode`, quantity, unit price, invoice date, and country, so
it can contribute to item counts, sales quantities, pricing, and time-based
product analysis even when it cannot be attributed to an identified customer.

## Source and credit

Source: [UCI Machine Learning Repository — Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail).
Dataset credited to **Daqing Chen**.
