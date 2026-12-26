import pandas as pd
import numpy as np

keys = ["VendorNumber", "PONumber"]
columns = keys + ["Dollars", "Quantity"]

aggregates = []

for chunk in pd.read_csv(
    "data/raw/purchases.csv",
    usecols=columns,
    dtype={key: "string" for key in keys},
    chunksize=200000
):
    totals = chunk.groupby(keys)[
        ["Dollars", "Quantity"]
    ].sum()

    aggregates.append(totals)

purchases = (
    pd.concat(aggregates)
    .groupby(level=keys)
    .sum()
    .reset_index()
)

invoices = pd.read_csv(
    "data/raw/vendor_invoice.csv",
    usecols=columns,
    dtype={key: "string" for key in keys}
)

merged = purchases.merge(
    invoices,
    on=keys,
    how="outer",
    suffixes=("_purchase", "_invoice"),
    validate="one_to_one",
    indicator=True
)

print("Matching status:")
print(merged["_merge"].value_counts())

matched = merged[merged["_merge"] == "both"]

print("Amount mismatches:", (
    ~np.isclose(
        matched["Dollars_purchase"],
        matched["Dollars_invoice"],
        atol=0.01,
        rtol=0
    )
).sum())

print("Quantity mismatches:", (
    matched["Quantity_purchase"] !=
    matched["Quantity_invoice"]
).sum())

left = merged[merged["_merge"] == "left_only"]
right = merged[merged["_merge"] == "right_only"]

print("\nUnmatched purchases:")
print(left[keys].head(10).to_string(index=False))

print("\nUnmatched invoices:")
print(right[keys].head(10).to_string(index=False))

print("\nCommon unmatched PO numbers:")
print(len(set(left["PONumber"]) &
          set(right["PONumber"])))

print("\nUnique PO numbers:")
print("Purchases:", purchases["PONumber"].nunique())
print("Invoices:", invoices["PONumber"].nunique())

reconciled = purchases.merge(
    invoices,
    on="PONumber",
    how="outer",
    suffixes=("_purchase", "_invoice"),
    validate="one_to_one",
    indicator=True
)

print("\nPO-level matching:")
print(reconciled["_merge"].value_counts())

matched = reconciled[reconciled["_merge"] == "both"]

print("\nVendor mismatches:", (
    matched["VendorNumber_purchase"] !=
    matched["VendorNumber_invoice"]
).sum())

print("Amount mismatches:", (
    ~np.isclose(
        matched["Dollars_purchase"],
        matched["Dollars_invoice"],
        atol=0.01,
        rtol=0
    )
).sum())

print("Quantity mismatches:", (
    matched["Quantity_purchase"] !=
    matched["Quantity_invoice"]
).sum())
reconciled["vendor_match"] = (
    reconciled["VendorNumber_purchase"] ==
    reconciled["VendorNumber_invoice"]
)

reconciled["amount_match"] = np.isclose(
    reconciled["Dollars_purchase"],
    reconciled["Dollars_invoice"],
    atol=0.01,
    rtol=0
)

reconciled["quantity_match"] = (
    reconciled["Quantity_purchase"] ==
    reconciled["Quantity_invoice"]
)

reconciled["reconciliation_status"] = np.where(
    reconciled["vendor_match"] &
    reconciled["amount_match"] &
    reconciled["quantity_match"],
    "RECONCILED",
    "REVIEW_REQUIRED"
)

reconciled.to_csv(
    "data/processed/reconciliation_audit.csv",
    index=False
)

print(reconciled["reconciliation_status"].value_counts())