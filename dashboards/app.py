import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Procurement Analytics",
    page_icon="📊",
    layout="wide"
)

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data/processed/analytics"

@st.cache_data
def load_data(filename):
    return pd.read_csv(DATA / filename)

monthly = load_data("01_monthly_spend.csv")
suppliers = load_data("02_supplier_spend.csv")
payments = load_data("03_payment_performance.csv")
products = load_data("04_vendor_product_performance.csv")
inventory = load_data("05_inventory_efficiency.csv")

st.title("Procurement & Supplier Analytics")

overview, supplier, profitability, stock, payable = st.tabs([
    "Executive Overview",
    "Supplier Performance",
    "Profitability",
    "Inventory",
    "Accounts Payable"
])

# Executive Overview
with overview:

    a, b, c, d = st.columns(4)

    a.metric("Procurement Spend",
             f"${monthly.total_spend.sum():,.0f}")

    b.metric("Suppliers", suppliers.VendorNumber.nunique())

    c.metric("Purchase Orders",
             f"{suppliers.total_orders.sum():,}")

    d.metric("Units Purchased",
             f"{monthly.total_quantity.sum():,}")

    st.subheader("Monthly Procurement Spend")

    st.line_chart(
        monthly.set_index("month")["total_spend"]
    )

    st.subheader("Top 10 Suppliers by Spend")

    st.bar_chart(
        suppliers.nlargest(10, "total_spend")
        .set_index("vendor_name")["total_spend"]
    )

# Supplier Performance
with supplier:

    st.metric(
        "Top 5 Supplier Spend Share",
        f"{suppliers.nlargest(5, 'total_spend').spend_share_pct.sum():.2f}%"
    )

    st.dataframe(suppliers, hide_index=True)

# Profitability
with profitability:

    covered = products[
        products.estimated_cogs.notna()
    ]

    a, b, c = st.columns(3)

    a.metric(
        "Total Sales Revenue",
        f"${products.revenue.sum():,.0f}"
    )

    b.metric(
        "Estimated Gross Profit (Covered Products)",
        f"${covered.estimated_gross_profit.sum():,.0f}"
    )

    margin = (
        100 * covered.estimated_gross_profit.sum()
        / covered.revenue.sum()
        if covered.revenue.sum() != 0
        else float("nan")
    )

    c.metric("Estimated Gross Margin", f"{margin:.2f}%")

    st.caption(
        "Profitability uses estimated weighted purchase costs "
        "for products with available cost data."
    )

    st.bar_chart(
        products.nlargest(10, "revenue")
        .set_index("product_name")["revenue"]
    )

    vendor = st.selectbox(
        "Select Vendor",
        ["All"] + sorted(products.vendor_name.dropna().unique())
    )

    filtered = products if vendor == "All" else products[
        products.vendor_name == vendor
    ]

    st.dataframe(filtered, hide_index=True)

# Inventory
with stock:

    st.subheader("Inventory Movement Classification")

    st.bar_chart(
        inventory.inventory_status.value_counts()
    )

    status = st.selectbox(
        "Inventory Status",
        sorted(inventory.inventory_status.unique())
    )

    filtered_inventory = inventory[
        inventory.inventory_status == status
    ]

    st.metric("Matching Store-Product Records",
              len(filtered_inventory))

    st.dataframe(
        filtered_inventory
        .sort_values("closing_stock", ascending=False)
        .head(100),
        hide_index=True
    )

# Accounts Payable
with payable:

    a, b = st.columns(2)

    a.metric(
        "Total Invoice Value",
        f"${payments.invoice_value.sum():,.0f}"
    )

    b.metric(
        "Total Freight Cost",
        f"${payments.freight_cost.sum():,.0f}"
    )

    st.subheader("Vendor Payment Performance")

    st.dataframe(payments, hide_index=True)

    st.bar_chart(
        payments.nlargest(10, "avg_payment_days")
        .set_index("vendor_name")["avg_payment_days"]
    )