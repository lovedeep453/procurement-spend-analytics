import pandas as pd
import sqlite3
from pathlib import Path
import sys

db_path = Path("data/processed/procurement.db")
conn = sqlite3.connect(db_path)

tables = {
    "purchases.csv": "purchases",
    "vendor_invoice.csv": "vendor_invoices",
    "purchase_prices.csv": "purchase_prices",
    "sales.csv": "sales",
    "begin_inventory.csv": "begin_inventory",
    "end_inventory.csv": "end_inventory"
}
if "--remaining" in sys.argv:
    tables = {
        file: table
        for file, table in tables.items()
        if table not in ["purchases", "vendor_invoices"]
    }

for filename, table in tables.items():

    total_rows = 0
    first_chunk = True

    for chunk in pd.read_csv(
        f"data/raw/{filename}",
        chunksize=100000,
        dtype={
            "VendorNumber": "string",
            "PONumber": "string"
        }
    ):

        # Standardise text
        chunk = chunk.rename(
            columns={"VendorNo": "VendorNumber"}
        )
        for col in ["VendorNumber", "PONumber",
            "VendorName", "Description", "City", "Size"]:
            if col in chunk.columns:
                chunk[col] = chunk[col].astype("string").str.strip()
        
        # Standardise dates
        for col in chunk.columns:
            if col.endswith("Date"):
                chunk[col] = pd.to_datetime(
                    chunk[col],
                    format="%Y-%m-%d",
                    errors="coerce"
                ).dt.strftime("%Y-%m-%d")

        # Standardise numerical columns
        numeric_cols = [
            "Dollars", "Quantity", "PurchasePrice",
            "Freight", "Price", "Volume", "onHand",
            "SalesQuantity", "SalesDollars",
            "SalesPrice", "ExciseTax"
        ]
        for col in numeric_cols:
            if col in chunk.columns:
                chunk[col] = pd.to_numeric(
                    chunk[col], errors="coerce"
                )

        # Load into database
        chunk.to_sql(
            table,
            conn,
            if_exists="replace" if first_chunk else "append",
            index=False
        )

        total_rows += len(chunk)
        first_chunk = False

    print(f"{table}: {total_rows:,} rows loaded")

# Load our reconciliation audit
audit = pd.read_csv(
    "data/processed/reconciliation_audit.csv"
)

audit.to_sql(
    "reconciliation_audit",
    conn,
    if_exists="replace",
    index=False
)

conn.close()