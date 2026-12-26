import pandas as pd
import numpy as np
import sqlite3
import json
from pathlib import Path

base = Path("data/processed/analytics")

monthly = pd.read_csv(base / "01_monthly_spend.csv")
suppliers = pd.read_csv(base / "02_supplier_spend.csv")
products = pd.read_csv(base / "04_vendor_product_performance.csv")
inventory = pd.read_csv(base / "05_inventory_efficiency.csv")

audit = pd.read_csv(
    "data/processed/reconciliation_audit.csv"
)

conn = sqlite3.connect("data/processed/procurement.db")

tables = [
    "purchases", "vendor_invoices", "purchase_prices",
    "sales", "begin_inventory", "end_inventory"
]

counts = {
    table: conn.execute(
        f"SELECT COUNT(*) FROM {table}"
    ).fetchone()[0]
    for table in tables
}

raw_spend = conn.execute(
    "SELECT SUM(Dollars) FROM purchases"
).fetchone()[0]

conn.close()

monthly_valid = np.isclose(
    monthly.total_spend.sum(),
    raw_spend,
    atol=0.01,
    rtol=0
)

supplier_valid = np.isclose(
    suppliers.total_spend.sum(),
    raw_spend,
    atol=0.01,
    rtol=0
)

covered = products["estimated_cogs"].notna()

metrics = {
    "total_records": sum(counts.values()),
    "table_counts": counts,
    "total_procurement_spend": round(raw_spend, 2),
    "monthly_spend_validated": bool(monthly_valid),
    "supplier_spend_validated": bool(supplier_valid),
    "reconciliation": audit.reconciliation_status.value_counts().to_dict(),
    "total_sales_revenue": float(products.revenue.sum()),
    "profitability_revenue_coverage_pct": float(
        100 * products.loc[covered, "revenue"].sum()
        / products.revenue.sum()
    ),
    "inventory_classification":
        inventory.inventory_status.value_counts().to_dict()
}

Path("evidence").mkdir(exist_ok=True)

with open("evidence/metrics.json", "w") as f:
    json.dump(metrics, f, indent=4)

print(json.dumps(metrics, indent=4))

assert monthly_valid, "Monthly spend reconciliation failed"
assert supplier_valid, "Supplier spend reconciliation failed"