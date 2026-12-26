import sqlite3
import pandas as pd
from pathlib import Path
import sys

conn = sqlite3.connect(
    "data/processed/procurement.db"
)

output = Path("data/processed/analytics")
output.mkdir(parents=True, exist_ok=True)

pattern = sys.argv[1] if len(sys.argv) > 1 else "*.sql"

for file in sorted(Path("sql/analytics").glob(pattern)):

    print(f"\nExecuting: {file.name}")

    query = file.read_text()
    df = pd.read_sql_query(query, conn)

    df.to_csv(
        output / f"{file.stem}.csv",
        index=False
    )

    print(df.head(10).to_string(index=False))

conn.close()