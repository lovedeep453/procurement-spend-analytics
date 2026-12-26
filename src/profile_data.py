import pandas as pd

keys = ["VendorNumber", "PONumber"]

for filename in ["purchases.csv", "vendor_invoice.csv"]:

    df = pd.read_csv(
        f"data/raw/{filename}",
        usecols=keys,
        dtype="string"
    )

    valid = df.dropna(subset=keys)

    print(f"\nDataset: {filename}")
    print("Total rows:", len(df))
    print("Missing keys:", len(df) - len(valid))
    print("Unique key combinations:", 
          len(valid.drop_duplicates()))
    print("Repeated key combinations:", 
          valid.duplicated().sum())