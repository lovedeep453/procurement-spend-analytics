import sqlite3
import pandas as pd
from pathlib import Path

conn = sqlite3.connect("data/processed/procurement.db")

# Execute index creation scripts
sql = Path("sql/indexes.sql").read_text()
conn.executescript(sql)

# Update query planning statistics
conn.execute("ANALYZE")

# Validate data after transformation
query = """
SELECT
    COUNT(*) AS total_rows,
    COUNT(DISTINCT VendorNumber) AS unique_vendors,
    COUNT(DISTINCT PONumber) AS unique_orders,
    SUM(Dollars IS NULL) AS missing_amounts,
    SUM(Quantity IS NULL) AS missing_quantities,
    SUM(PODate IS NULL) AS missing_order_dates,
    SUM(ReceivingDate IS NULL) AS missing_receiving_dates
FROM purchases
"""

print(pd.read_sql_query(query, conn).to_string(index=False))

conn.close()