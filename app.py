"""Interactive procurement dashboard. Amounts are shown in INR."""
import sqlite3
from pathlib import Path
import pandas as pd
import streamlit as st
from pipeline import build

st.set_page_config(page_title="Procurement Analytics",layout="wide")
st.title("Procurement Analytics")
st.caption("Synthetic purchase orders, supplier performance and accounts payable • Snapshot 31 Mar 2026")
db_path=Path(__file__).with_name("procurement.db")
@st.cache_data
def load(path):
    if not Path(path).exists(): build(path)
    with sqlite3.connect(path) as db:
        return (pd.read_sql_query("SELECT * FROM spend",db),
                pd.read_sql_query("SELECT o.*,s.supplier_name,d.department_name FROM purchase_orders o JOIN suppliers s USING(supplier_id) JOIN departments d USING(department_id)",db),
                pd.read_sql_query("SELECT a.*,p.order_date,d.department_name,s.supplier_name FROM payable a JOIN purchase_orders p USING(po_id) JOIN departments d USING(department_id) JOIN suppliers s USING(supplier_id)",db),
                pd.read_sql_query("SELECT p.*,i.po_id,i.due_date FROM payments p JOIN invoices i USING(invoice_id)",db))
spend,orders,ap,payments=load(str(db_path))
year=st.sidebar.selectbox("Order year",["All",2023,2024,2025])
departments=st.sidebar.multiselect("Departments",sorted(orders.department_name.unique()),default=[])
suppliers=st.sidebar.multiselect("Suppliers",sorted(orders.supplier_name.unique()),default=[])
def filter_cohort(df):
    result=df
    if year!="All": result=result[result.order_date.str.startswith(str(year))]
    if departments: result=result[result.department_name.isin(departments)]
    if suppliers: result=result[result.supplier_name.isin(suppliers)]
    return result.copy()
spend,orders,ap=map(filter_cohort,(spend,orders,ap))
payments=payments[payments.po_id.isin(orders.po_id)]
orders["on_time"]=orders.actual_delivery<=orders.expected_delivery
ap["days_overdue"]=(pd.Timestamp("2026-03-31")-pd.to_datetime(ap.due_date)).dt.days
ap["aging"]=pd.cut(ap.days_overdue,[-float("inf"),0,30,90,float("inf")],labels=["Current","1–30","31–90","90+"])
spend["variance"]=spend.quantity*(spend.unit_price-spend.contract_price)
def money(x): return f"₹{x/100:,.0f}"
def percent(x): return "N/A" if pd.isna(x) else f"{100*x:.1f}%"
a,b,c,d=st.columns(4)
a.metric("Total spend",money(spend.amount.sum()))
b.metric("Purchase orders",f"{len(orders):,}")
c.metric("On-time delivery",percent(orders.on_time.mean()))
d.metric("Outstanding",money(ap.outstanding.sum()))
overview, supplier_tab, payable=st.tabs(["Spend overview","Supplier performance","Accounts payable"])
with overview:
    monthly=spend.assign(month=spend.order_date.str[:7]).groupby("month").amount.sum()/100
    st.subheader("Monthly spend (INR)")
    st.line_chart(monthly)
    left,right=st.columns(2)
    with left:
        st.subheader("Category spend (INR)")
        st.bar_chart(spend.groupby("category").amount.sum()/100)
    with right:
        st.subheader("Department spend (INR)")
        st.bar_chart(spend.groupby("department_name").amount.sum()/100)
    st.metric("Purchase price variance",money(spend.variance.sum()))
    st.download_button("Download selected order-line data",spend.to_csv(index=False),"spend.csv")
with supplier_tab:
    x=spend.groupby("supplier_name").amount.sum().rename("spend_paise").to_frame()
    x["spend_inr"]=x.pop("spend_paise")/100
    x["spend_share_pct"]=100*x.spend_inr/x.spend_inr.sum()
    x=x.join(orders.groupby("supplier_name").on_time.mean().mul(100).rename("on_time_pct"))
    st.metric("Active suppliers",len(x))
    st.metric("Top five spend share",f"{x.spend_share_pct.nlargest(5).sum():.1f}%")
    st.bar_chart(x.spend_inr.nlargest(10))
    st.dataframe(x.sort_values("spend_inr",ascending=False))
with payable:
    st.metric("Unpaid invoices",int((ap.outstanding>0).sum()))
    st.metric("Late payment rate",percent((payments.payment_date>payments.due_date).mean()))
    st.subheader("Outstanding by ageing bucket (INR)")
    st.bar_chart(ap.groupby("aging",observed=False).outstanding.sum()/100)
    st.dataframe(ap.groupby("department_name")[["invoice_amount","paid","outstanding"]].sum()/100)
    st.download_button("Download selected invoices",ap.to_csv(index=False),"invoices.csv")
st.caption("All filters use purchase-order date (cohort reporting). Downloaded raw amounts are integer paise.")
