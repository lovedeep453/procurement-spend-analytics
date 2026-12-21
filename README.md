# Procurement & Supplier Spend Analytics
Reproducible synthetic procurement analytics using Python, SQLite SQL, Pandas, SciPy and Streamlit. No employer data. Seven tables, planned 108,710 rows including 50,000 order lines. Twelve SQL analyses include CTEs, ranking, lag and rolling windows. Monetary values are integer paise.
## Run
```sh
pip install -r requirements.txt
python pipeline.py
python analytics.py
python statistics_analysis.py
python -m pytest
streamlit run app.py
```
See POWER_BI.md for Power BI handoff. The statistical comparison uses supplier-level late-delivery rates and Welch's test; the synthetic generator deliberately embeds a difference, so it is not evidence of causal or real-world impact. Snapshot date for aging is 2026-03-31; generated payments are treated as settled in the snapshot. SQLite was chosen for portable execution. Results must be measured by running the code; no claimed savings or fabricated metrics.
