# Procurement & Supplier Spend Analytics

An end-to-end analytics portfolio project for procurement, supplier management and accounts payable. Uses **synthetic** data, Python, Pandas, SQLite SQL, SciPy and Streamlit. No employer data.

![Measured synthetic spend overview](evidence/spend_overview.svg)

## Results (seed 42)

| Metric | Measured |
|---|---:|
| Warehouse rows | 108,710 |
| Purchase order lines | 50,000 |
| SQL workflows executed | 12 |
| Exact duplicate order lines removed | 250 |
| Foreign-key violations | 0 |
| Spend-to-invoice difference | 0 paise |
| Total spend | INR 546,465,572.32 |
| Outstanding AP | INR 54,043,701.25 |
| On-time delivery | 80.045% |

See [metrics.json](evidence/metrics.json) for the complete output. The supplier-level Welch test found contracted suppliers averaged 14.85% late deliveries vs 25.29% for others (difference -10.45 percentage points, 95% CI -11.54 to -9.35 pp). The synthetic generator deliberately embeds this association; it demonstrates the analytical technique, not causal or realised business impact.

## Architecture

`pipeline.py` generates, deduplicates, validates and loads seven constrained relational tables using atomic SQLite replacement. `schema.sql` defines PK/FK/check constraints and indexes. `views.sql` exposes order-line spend and invoice-level payable views without double counting. `analytics.py` contains 12 named SQL workflows including CTEs, LAG, DENSE_RANK and rolling windows. `reporting.py` exports results and three facts/four dimensions for Power BI. `statistics_analysis.py` compares supplier-level late-delivery rates. `app.py` is a cohort-filtered interactive KPI dashboard.

## Run locally

Use Python 3.11 or 3.12.

```bash
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python pipeline.py
python reporting.py
python -m pytest -q
python make_evidence.py
streamlit run app.py
```

The Streamlit dashboard can also create its own database on first startup. To deploy, use this repository with Streamlit Community Cloud and entrypoint `app.py`.

## Power BI

[Power BI setup](POWER_BI.md) contains exact model relationships, report-page layouts, and the 12 [DAX measures](power_bi/measures.dax). The generated model CSVs are in `reports/power_bi`. A native PBIX is not included because it requires Power BI Desktop; Streamlit is the implemented dashboard.

## Data dictionary

| Table | Grain |
|---|---|
| suppliers | One synthetic supplier |
| departments | One synthetic department |
| products | One product |
| purchase_orders | One order |
| purchase_order_items | One order line |
| invoices | One invoice per order |
| payments | One payment event |

Money is stored in integer paise. Order dates cover 2023–2025; AP snapshot is 2026-03-31. Statistical grouping is supplier-level rather than treating repeated deliveries as independent suppliers. Reproduce results with seed 42.

## Next project

[ProcureAI](https://github.com/lovedeep453/genai-conversational-analytics) extends this warehouse with FAISS retrieval, LLM-based Text-to-SQL and a benchmark.
