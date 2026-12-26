# Procurement & Supplier Spend Analytics

End-to-end procurement analytics solution using Python,
SQLite, Pandas, SciPy and Streamlit.

## Dataset

Source: Kaggle Vendor Performance Analysis
https://www.kaggle.com/datasets/harshmadhavan/vendor-performance-analysis

Processed 15,646,659 records across six raw datasets.

## Features

- Chunk-based ETL pipeline and database indexing
- Financial reconciliation and data quality auditing
- Advanced SQL using CTEs and window functions
- Supplier concentration and payment analysis
- Vendor-product profitability estimation
- Inventory turnover and movement classification
- Statistical hypothesis testing using Welch's t-test
- Interactive five-tab Streamlit dashboard

## Key Findings

- Analysed $321.90 million in procurement expenditure
- Analysed $452.06 million in sales revenue
- Identified 1,336 cross-source order discrepancies
- Reconciled 4,207 purchase orders
- Identified 34,597 slow-moving store-product records
- Achieved 99.92% revenue coverage in profitability estimates
- High-spend suppliers averaged 1.51 days longer lead times
  (Welch's t-test, p = 1.13e-25)

## Reproduce

Download the source CSV files into data/raw/.

```bash
pip install -r requirements.txt
python src/reconcile_orders.py
python src/load_database.py
python src/prepare_database.py
python src/run_analytics.py
python src/statistical_analysis.py
python src/validate_outputs.py
python -m streamlit run dashboards/app.py
```

## Limitations

- COGS and gross margins are estimates.
- Inventory turnover uses opening and closing snapshots.
- Statistical association does not establish causation.
- Cross-source discrepancies are flagged, not arbitrarily corrected.
- Raw data and generated databases are excluded from version control.