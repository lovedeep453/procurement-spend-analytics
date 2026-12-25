"""Reproducible synthetic procurement warehouse. All money in integer paise."""
import sqlite3
import json
import tempfile
from pathlib import Path
import numpy as np
import pandas as pd

def build(path="procurement.db", seed=42):
    rng=np.random.default_rng(seed)
    n=20000
    suppliers=pd.DataFrame({"supplier_id":range(1,201),"supplier_name":[f"Supplier {i:03}" for i in range(1,201)],"contracted":rng.integers(0,2,200)})
    departments=pd.DataFrame({"department_id":range(1,11),"department_name":[f"Department {i}" for i in range(1,11)],"annual_budget":rng.integers(100000000,300000000,10)})
    products=pd.DataFrame({"product_id":range(1,501),"category":rng.choice(["IT","Facilities","Services","Operations"],500),"standard_price":rng.integers(10000,200000,500)})
    sid=rng.integers(1,201,n)
    dates=pd.Timestamp("2023-01-01")+pd.to_timedelta(rng.integers(0,1096,n),unit="D")
    promised=dates+pd.to_timedelta(14,unit="D")
    late=rng.random(n)<np.where(suppliers.contracted.to_numpy()[sid-1]==1,.15,.25)
    actual=promised+pd.to_timedelta(np.where(late,rng.integers(1,15,n),-rng.integers(0,8,n)),unit="D")
    orders=pd.DataFrame({"po_id":range(1,n+1),"supplier_id":sid,"department_id":rng.integers(1,11,n),"order_date":dates.strftime("%Y-%m-%d"),"expected_delivery":promised.strftime("%Y-%m-%d"),"actual_delivery":actual.strftime("%Y-%m-%d")})
    ids=np.concatenate([np.arange(1,n+1),rng.integers(1,n+1,30000)])
    pid=rng.integers(1,501,len(ids))
    price=products.standard_price.to_numpy()[pid-1]
    items=pd.DataFrame({"item_id":range(1,len(ids)+1),"po_id":ids,"product_id":pid,"quantity":rng.integers(1,20,len(ids)),"unit_price":np.rint(price*rng.uniform(.85,1.2,len(ids))).astype(int),"contract_price":price})
    amounts=(items.quantity*items.unit_price).groupby(items.po_id).sum()
    invoices=pd.DataFrame({"invoice_id":range(1,n+1),"po_id":range(1,n+1),"invoice_amount":amounts.reindex(range(1,n+1)).to_numpy(),"due_date":(actual+pd.to_timedelta(30,unit="D")).strftime("%Y-%m-%d")})
    paid=rng.choice(n,18000,replace=False)
    payments=pd.DataFrame({"payment_id":range(1,18001),"invoice_id":paid+1,"payment_amount":invoices.invoice_amount.to_numpy()[paid],"payment_date":(pd.to_datetime(invoices.due_date.iloc[paid])+pd.to_timedelta(rng.integers(-10,31,len(paid)),unit="D")).dt.strftime("%Y-%m-%d").to_numpy()})
    tables=dict(suppliers=suppliers,departments=departments,products=products,purchase_orders=orders,purchase_order_items=items,invoices=invoices,payments=payments)
    for name,df in tables.items():
        assert df.iloc[:,0].is_unique and not df.isna().any().any(),name
    assert set(items.po_id)<=set(orders.po_id)
    assert set(payments.invoice_id)<=set(invoices.invoice_id)
    assert invoices.invoice_amount.sum()==(items.quantity*items.unit_price).sum()
    # Simulate exact duplicate rows during ingestion; never silently drop conflicting keys.
    raw_items=pd.concat([items,items.sample(250,random_state=seed)],ignore_index=True)
    clean_items=raw_items.drop_duplicates()
    if not clean_items.item_id.is_unique:
        raise ValueError("Conflicting item IDs")
    tables["purchase_order_items"]=clean_items
    target=Path(path).resolve()
    target.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        staged=Path(tmp)/"warehouse.db"
        with sqlite3.connect(staged) as db:
            db.executescript(Path(__file__).with_name("schema.sql").read_text())
            for name,df in tables.items():
                df.to_sql(name,db,if_exists="append",index=False)
            db.executescript(Path(__file__).with_name("views.sql").read_text())
            if db.execute("PRAGMA foreign_key_check").fetchall():
                raise ValueError("Foreign key violations")
            if db.execute("SELECT SUM(amount) FROM spend").fetchone()!=db.execute("SELECT SUM(invoice_amount) FROM invoices").fetchone():
                raise ValueError("Invoice reconciliation failed")
        staged.replace(target)
    audit={"raw_item_rows":len(raw_items),"duplicate_rows_removed":len(raw_items)-len(clean_items),"clean_item_rows":len(clean_items)}
    target.with_suffix(".audit.json").write_text(json.dumps(audit,indent=2)+"\n")
    return {k:len(v) for k,v in tables.items()}

if __name__=="__main__": print(build())
