import pandas as pd
from pathlib import Path

file_path = Path("data/raw/XAUUSDc_H1.csv")

df = pd.read_csv(file_path)

print("\n========== STORED TIMESTAMP DIAGNOSTIC ==========")

print("\nTotal rows:", len(df))
print("Columns:", df.columns.tolist())

df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)

print("\nEarliest timestamp:", df["timestamp"].min())
print("Latest timestamp:", df["timestamp"].max())
print("Timestamp data type:", df["timestamp"].dtype)

print("\n========== YEARLY COVERAGE ==========")

df["year"] = df["timestamp"].dt.year

print(df.groupby("year")["timestamp"].agg(["min", "max", "count"]))

print("\n========== SAMPLE ROWS ==========")

print(df[["timestamp", "open", "high", "low", "close"]].head(5).to_string(index=False))

print("\n========== DST DATE COVERAGE ==========")

for date in ["2025-03-30", "2025-10-26", "2026-03-29", "2026-10-25"]:
    target = pd.Timestamp(date, tz="UTC")

    section = df[
        (df["timestamp"] >= target - pd.Timedelta(days=2)) &
        (df["timestamp"] <= target + pd.Timedelta(days=2))
    ]

    print(f"\n{date}: {len(section)} candles")

    if not section.empty:
        print(section[["timestamp", "open", "close"]].to_string(index=False))