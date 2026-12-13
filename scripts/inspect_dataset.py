from pathlib import Path

import pandas as pd


project_root = Path(__file__).resolve().parents[1]
data_file = project_root / "data" / "raw" / "Online Retail.xlsx"

transactions = pd.read_excel(data_file)

print(f"Rows and columns: {transactions.shape}")
print(f"\nColumn names:\n{transactions.columns.tolist()}")
print(f"\nMissing values:\n{transactions.isna().sum()}")
print(f"\nFirst five rows:\n{transactions.head()}")

invoice_count = transactions["InvoiceNo"].nunique()
print("Number of distinct invoices:", invoice_count)

invoice_numbers = transactions["InvoiceNo"].astype("string")
cancellations = invoice_numbers[invoice_numbers.str.startswith("C")]
cancellation_invoice_count = cancellations.nunique()
print("Distinct cancellation invoices:", cancellation_invoice_count)
print(
    "Distinct cancellation invoices as a percentage of all distinct invoice numbers:",
    f"{cancellation_invoice_count / invoice_count * 100:.2f}%",
)
invoice_details = transactions.groupby("InvoiceNo")[["InvoiceDate", "CustomerID"]]
value_counts = invoice_details.nunique(dropna=False)
print("Invoices with conflicting details:")
print((value_counts > 1).sum())
