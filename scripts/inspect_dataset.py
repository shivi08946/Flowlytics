from pathlib import Path

import pandas as pd


project_root = Path(__file__).resolve().parents[1]
data_file = project_root / "data" / "raw" / "Online Retail.xlsx"

transactions = pd.read_excel(data_file)

print(f"Rows and columns: {transactions.shape}")
print(f"\nColumn names:\n{transactions.columns.tolist()}")
print(f"\nMissing values:\n{transactions.isna().sum()}")
print(f"\nFirst five rows:\n{transactions.head()}")