import sqlite3
import pandas as pd
import streamlit as st
from analytics import QUERIES
st.set_page_config(page_title="Procurement Analytics",layout="wide")
st.title("Procurement Analytics")
with sqlite3.connect("file:procurement.db?mode=ro",uri=True) as db:
    data={k:pd.read_sql_query(v,db) for k,v in QUERIES.items()}
a,b,c=st.columns(3)
a.metric("Spend (INR)",f"{data['monthly'].spend.sum()/100:,.0f}")
b.metric("Suppliers",len(data["suppliers"]))
c.metric("Outstanding (INR)",f"{data['outstanding'].balance.sum()/100:,.0f}")
overview,suppliers,ap=st.tabs(["Overview","Suppliers","Accounts payable"])
with overview:
    st.line_chart(data["monthly"].set_index("month").spend/100)
    st.bar_chart(data["category"].set_index("category").spend/100)
    st.dataframe(data["budget"])
with suppliers:
    st.dataframe(data["suppliers"])
    st.dataframe(data["delivery"])
    st.dataframe(data["price_variance"])
with ap:
    st.bar_chart(data["aging"].set_index("bucket").balance/100)
    st.dataframe(data["outstanding"])
    st.dataframe(data["late_payment"])
st.caption("Synthetic data; amounts in tables are paise unless otherwise labelled.")
