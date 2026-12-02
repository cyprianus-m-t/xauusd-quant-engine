from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
TIMEFRAMES = ["M5", "M15", "H1", "H4", "D1", "W1", "MN1"]

print("=" * 100)
print("ROW-BY-ROW HELSINKI TIMEZONE OFFSET VALIDATION")
print("=" * 100)

total_rows = 0
total_mismatches = 0

for timeframe in TIMEFRAMES:

    file = RAW_DIR / f"XAUUSDc_{timeframe}_broker_time.csv"
    df = pd.read_csv(file)

    reconstructed = pd.to_datetime(
        df["broker_timestamp"], utc=True
    )

    stored = pd.to_datetime(
        df["timestamp"], utc=True
    )

    actual_offset = (
        (reconstructed - stored)
        .dt.total_seconds() / 3600
    )

    helsinki_time = reconstructed.dt.tz_convert(
        "Europe/Helsinki"
    )

    expected_offset = helsinki_time.map(
        lambda value: value.utcoffset().total_seconds() / 3600
    )

    mismatches = actual_offset.ne(expected_offset)

    mismatch_count = int(mismatches.sum())

    total_rows += len(df)
    total_mismatches += mismatch_count

    print(f"\nTIMEFRAME: {timeframe}")
    print("-" * 100)
    print("Rows checked:", len(df))
    print("Offset mismatches:", mismatch_count)

    if mismatch_count:
        print("\nFirst mismatches:")
        print(df.loc[
            mismatches,
            ["broker_timestamp", "timestamp"]
        ].head(10).to_string(index=False))

print("\n" + "=" * 100)
print("TOTAL ROWS CHECKED:", total_rows)
print("TOTAL OFFSET MISMATCHES:", total_mismatches)

if total_mismatches == 0:
    print("RESULT: ALL ROWS MATCH EUROPE/HELSINKI OFFSETS")
else:
    print("RESULT: INVESTIGATION REQUIRED")

print("=" * 100)