import sqlite3
import pandas as pd
from pathlib import Path
QUERIES={
"monthly":"SELECT substr(order_date,1,7) month,SUM(amount) spend FROM spend GROUP BY 1 ORDER BY 1",
"growth":"WITH m AS (SELECT substr(order_date,1,7) month,SUM(amount) spend FROM spend GROUP BY 1) SELECT *,100.0*(spend-LAG(spend) OVER(ORDER BY month))/NULLIF(LAG(spend) OVER(ORDER BY month),0) growth FROM m",
"suppliers":"WITH s AS (SELECT supplier_name,SUM(amount) spend FROM spend GROUP BY 1) SELECT *,DENSE_RANK() OVER(ORDER BY spend DESC) rank,100.0*spend/SUM(spend) OVER() share FROM s",
"category":"SELECT category,SUM(amount) spend FROM spend GROUP BY 1",
"department":"SELECT department_name,SUM(amount) spend FROM spend GROUP BY 1",
"price_variance":"SELECT category,SUM(quantity*(unit_price-contract_price)) variance FROM spend GROUP BY 1",
"delivery":"SELECT supplier_id,AVG(actual_delivery<=expected_delivery)*100 on_time FROM purchase_orders GROUP BY 1",
"outstanding":"SELECT department_id,SUM(outstanding) balance FROM payable GROUP BY 1",
"aging":"SELECT CASE WHEN julianday('2026-03-31')-julianday(due_date)>90 THEN '90+' WHEN julianday('2026-03-31')-julianday(due_date)>30 THEN '31-90' WHEN due_date<'2026-03-31' THEN '1-30' ELSE 'current' END bucket,SUM(outstanding) balance FROM payable GROUP BY 1",
"rolling":"WITH m AS (SELECT substr(order_date,1,7) month,SUM(amount) spend FROM spend GROUP BY 1) SELECT *,AVG(spend) OVER(ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) rolling FROM m",
"budget":"SELECT department_name,substr(order_date,1,4) year,SUM(amount) spend,MAX(annual_budget) budget FROM spend JOIN departments USING(department_id,department_name) GROUP BY 1,2",
"late_payment":"SELECT AVG(p.payment_date>i.due_date)*100 late_rate FROM payments p JOIN invoices i USING(invoice_id)"
}
def export(path="procurement.db"):
    out=Path("reports");out.mkdir(exist_ok=True)
    with sqlite3.connect(path) as db:
        for name,q in QUERIES.items(): pd.read_sql_query(q,db).to_csv(out/f"{name}.csv",index=False)
if __name__=="__main__": export()
