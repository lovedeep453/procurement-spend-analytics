import pandas as pd
from pathlib import Path

data_path = Path("data/raw")

for file in sorted(data_path.glob("*.csv")):
    print(f"\nDataset: {file.name}")

    df = pd.read_csv(file, nrows=5)

    print("Columns:", df.columns.tolist())
    print(df.head(2))