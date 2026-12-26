import sqlite3
import pandas as pd
from scipy.stats import ttest_ind

conn = sqlite3.connect(
    "data/processed/procurement.db"
)

query = """
WITH order_summary AS (
    SELECT
        VendorNumber,
        PONumber,
        SUM(Dollars) AS spend,
        JULIANDAY(MAX(ReceivingDate)) -
        JULIANDAY(MIN(PODate)) AS lead_days
    FROM purchases
    WHERE PODate >= '2024-01-01'
      AND PODate < '2025-01-01'
    GROUP BY VendorNumber, PONumber
)

SELECT
    VendorNumber,
    COUNT(*) AS order_count,
    SUM(spend) AS total_spend,
    AVG(lead_days) AS avg_lead_days
FROM order_summary
WHERE lead_days >= 0
GROUP BY VendorNumber
HAVING COUNT(*) >= 5
"""

df = pd.read_sql_query(query, conn)
conn.close()

# Define supplier groups
threshold = df["total_spend"].quantile(0.75)

high_spend = df.loc[
    df["total_spend"] >= threshold,
    "avg_lead_days"
]

other = df.loc[
    df["total_spend"] < threshold,
    "avg_lead_days"
]

# Perform Welch's t-test
result = ttest_ind(
    high_spend,
    other,
    equal_var=False
)

ci = result.confidence_interval(
    confidence_level=0.95
)

print("High-spend suppliers:", len(high_spend))
print("Other suppliers:", len(other))

print("High-spend mean:", high_spend.mean())
print("Other suppliers mean:", other.mean())

print("Mean difference:", 
      high_spend.mean() - other.mean())

print("T-statistic:", result.statistic)
print("P-value:", result.pvalue)
print("95% confidence interval:", ci)

if result.pvalue < 0.05:
    print("Reject the null hypothesis")
else:
    print("Fail to reject the null hypothesis")