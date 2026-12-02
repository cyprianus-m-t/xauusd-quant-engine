from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")

files = sorted(RAW_DIR.glob("*.csv"))

print("=" * 90)
print("RAW TIMEFRAME DATASET INVENTORY")
print("=" * 90)

for file in files:
    print("\nFILE:", file.name)
    print("-" * 90)

    df = pd.read_csv(file, nrows=3)

    total_rows = sum(
        1 for _ in open(file, encoding="utf-8")
    ) - 1

    print("Rows:", total_rows)
    print("Columns:", list(df.columns))

    print("\nFirst 3 records:")
    print(df.to_string(index=False))

print("\n" + "=" * 90)
print("INSPECTION COMPLETE")