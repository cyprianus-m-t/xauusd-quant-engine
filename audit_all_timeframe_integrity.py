from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")

TIMEFRAMES = ["M5", "M15", "H1", "H4", "D1", "W1", "MN1"]

print("=" * 100)
print("ALL-TIMEFRAME TIMESTAMP INTEGRITY AUDIT")
print("=" * 100)

for timeframe in TIMEFRAMES:

    file = RAW_DIR / f"XAUUSDc_{timeframe}_broker_time.csv"
    df = pd.read_csv(file)

    # Reconstruct UTC from the original broker_timestamp field.
    reconstructed = pd.to_datetime(
        df["broker_timestamp"], utc=True
    )

    # Parse the historically stored timestamp.
    stored = pd.to_datetime(
        df["timestamp"], utc=True
    )

    print(f"\nTIMEFRAME: {timeframe}")
    print("-" * 100)

    print("Rows:", len(df))
    print("Duplicate reconstructed timestamps:",
          reconstructed.duplicated().sum())
    print("Chronologically ordered:",
          reconstructed.is_monotonic_increasing)
    print("Invalid OHLC rows:",
          (
              (df["high"] < df["low"])
              | (df["high"] < df["open"])
              | (df["high"] < df["close"])
              | (df["low"] > df["open"])
              | (df["low"] > df["close"])
          ).sum())

    offsets = (
        reconstructed - stored
    ).dt.total_seconds() / 3600

    print("Stored timestamp offset distribution (hours):")
    print(offsets.value_counts().sort_index().to_string())

print("\n" + "=" * 100)
print("INTEGRITY AUDIT COMPLETE")