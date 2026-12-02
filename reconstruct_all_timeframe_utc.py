from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")

TIMEFRAMES = ["M5", "M15", "H1", "H4", "D1", "W1", "MN1"]

print("=" * 100)
print("TIMEZONE OFFSET TRANSITION AUDIT")
print("=" * 100)

for timeframe in TIMEFRAMES:

    file = RAW_DIR / f"XAUUSDc_{timeframe}_broker_time.csv"
    df = pd.read_csv(file)

    reconstructed = pd.to_datetime(
        df["broker_timestamp"], utc=True
    )

    stored = pd.to_datetime(
        df["timestamp"], utc=True
    )

    offsets = (
        (reconstructed - stored)
        .dt.total_seconds() / 3600
    )

    transitions = offsets.ne(offsets.shift())

    print(f"\nTIMEFRAME: {timeframe}")
    print("-" * 100)

    transition_rows = df.loc[
        transitions,
        ["broker_timestamp", "timestamp"]
    ].copy()

    transition_rows["offset_hours"] = offsets[transitions]

    print(transition_rows.to_string(index=False))

print("\n" + "=" * 100)
print("TRANSITION AUDIT COMPLETE")
print("=" * 100)