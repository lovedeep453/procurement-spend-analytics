# Power BI Desktop handoff

Generate the model files with `python pipeline.py && python reporting.py`. The exports in `reports/power_bi` contain four dimensions and three fact tables, plus exact DAX measures in `power_bi/measures.dax`.

1. Import all seven CSV files via Get Data > Text/CSV. Set identifiers to whole numbers, monetary columns to whole numbers (paise), and date columns to Date. Mark dim_date as a date table using date.
2. Add active single-direction one-to-many relationships:

| Dimension | Key | Fact tables |
|---|---|---|
| dim_date | date → order_date | fact_spend, fact_orders, fact_payable |
| dim_suppliers | supplier_id | all three |
| dim_departments | department_id | all three |
| dim_products | product_id | fact_spend only |

3. Do not connect facts to each other: orders and invoices are one row per order; spend is one row per order line. Use product/category only on spend visuals since it does not filter order/AP facts.
4. Create the 12 measures in `power_bi/measures.dax` individually. Format percentages as percentages and monetary values as INR.
5. Build three report pages:
   - Executive: cards for spend, orders, on-time %, outstanding; monthly spend line; category and department bars; date and department slicers
   - Supplier: matrix of supplier, spend, share and on-time %, top supplier bar, price variance card and category breakdown
   - Accounts payable: invoice amount, paid, outstanding, unpaid invoice cards; ageing bar and department matrix; date/supplier/department slicers
6. Reconcile unfiltered totals against `evidence/metrics.json`. Date filters use order-date cohorts, and AP is as of 2026-03-31.

Native Power BI files are not generated here; Power BI Desktop is required to create and validate a PBIX. The Streamlit dashboard is an independent, executable interface.
