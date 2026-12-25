"""Generate reproducible reporting evidence and Power BI-ready dimensional extracts."""
import json
import sqlite3
from pathlib import Path
import pandas as pd
from analytics import QUERIES
from statistics_analysis import compare

def report(path="procurement.db", out="reports"):
    root=Path(out); root.mkdir(parents=True,exist_ok=True)
    power=root/"power_bi"; power.mkdir(exist_ok=True)
    with sqlite3.connect(path) as db:
        tables=["suppliers","departments","products","purchase_orders","purchase_order_items","invoices","payments"]
        counts={t:db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in tables}
        for name,query in QUERIES.items():
            pd.read_sql_query(query,db).to_csv(root/f"{name}.csv",index=False)
        # Each fact has its own grain; shared dimensions filter them without fan-out.
        for t in ["suppliers","departments","products"]:
            pd.read_sql_query(f"SELECT * FROM {t}",db).to_csv(power/f"dim_{t}.csv",index=False)
        extracts={
            "fact_spend":"SELECT item_id,po_id,product_id,supplier_id,department_id,order_date,quantity,unit_price,contract_price,amount FROM spend",
            "fact_orders":"SELECT *, CASE WHEN actual_delivery<=expected_delivery THEN 1 ELSE 0 END AS on_time FROM purchase_orders",
            "fact_payable":"SELECT a.*,p.order_date,CASE WHEN outstanding=0 THEN 'Paid' WHEN julianday('2026-03-31')-julianday(due_date)>90 THEN '90+' WHEN julianday('2026-03-31')-julianday(due_date)>30 THEN '31-90' WHEN due_date<'2026-03-31' THEN '1-30' ELSE 'Current' END AS aging_bucket FROM payable a JOIN purchase_orders p USING(po_id)"
        }
        for name,q in extracts.items():
            pd.read_sql_query(q,db).to_csv(power/f"{name}.csv",index=False)
        pd.DataFrame({"date":pd.date_range("2023-01-01","2025-12-31").strftime("%Y-%m-%d")}).to_csv(power/"dim_date.csv",index=False)
        scalar=lambda q:db.execute(q).fetchone()[0]
        metrics={"rows":sum(counts.values()),"tables":counts,"analyses":len(QUERIES),
                 "total_spend_inr":scalar("SELECT SUM(amount) FROM spend")/100,
                 "outstanding_inr":scalar("SELECT SUM(outstanding) FROM payable")/100,
                 "on_time_delivery_pct":scalar("SELECT 100.0*AVG(actual_delivery<=expected_delivery) FROM purchase_orders"),
                 "late_payment_pct":scalar("SELECT 100.0*AVG(payment_date>due_date) FROM payments JOIN invoices USING(invoice_id)"),
                 "price_variance_inr":scalar("SELECT SUM(quantity*(unit_price-contract_price)) FROM spend")/100,
                 "unpaid_invoices":scalar("SELECT COUNT(*) FROM payable WHERE outstanding>0"),
                 "foreign_key_violations":len(db.execute("PRAGMA foreign_key_check").fetchall()),
                 "reconciliation_difference_paise":scalar("SELECT (SELECT SUM(amount) FROM spend)-(SELECT SUM(invoice_amount) FROM invoices)"),
                 "supplier_comparison":compare(path)}
    audit=Path(path).with_suffix(".audit.json")
    if audit.exists(): metrics["ingestion"]=json.loads(audit.read_text())
    (root/"metrics.json").write_text(json.dumps(metrics,indent=2)+"\n")
    return metrics
if __name__=="__main__": print(json.dumps(report(),indent=2))
