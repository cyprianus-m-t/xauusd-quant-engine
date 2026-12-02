from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
OUTPUT_DIR = Path("data/corrected_utc")

TIMEFRAMES = ["M5", "M15", "H1", "H4", "D1", "W1", "MN1"]

total_rows = 0
total_failures = 0

print("=" * 100)
print("CORRECTED UTC DATASET VALIDATION")
print("=" * 100)

for timeframe in TIMEFRAMES:

    source_file = RAW_DIR / f"XAUUSDc_{timeframe}_broker_time.csv"
    output_file = OUTPUT_DIR / f"XAUUSDc_{timeframe}_utc_corrected.csv"

    source = pd.read_csv(source_file)
    corrected = pd.read_csv(output_file)

    expected_utc = pd.to_datetime(
        source["broker_timestamp"], utc=True
    )

    actual_utc = pd.to_datetime(
        corrected["timestamp"], utc=True
    )

    row_count_ok = len(source) == len(corrected)

    timestamp_ok = (
        len(expected_utc) == len(actual_utc)
        and expected_utc.equals(actual_utc)
    )

    unchanged_columns = [
        column for column in source.columns
        if column != "timestamp"
    ]

    unchanged_ok = (
        unchanged_columns == [
            column for column in corrected.columns
            if column != "timestamp"
        ]
        and source[unchanged_columns].equals(
            corrected[unchanged_columns]
        )
    )

    duplicates = actual_utc.duplicated().sum()
    chronological = actual_utc.is_monotonic_increasing

    checks = {
        "Row count preserved": row_count_ok,
        "UTC timestamps correct": timestamp_ok,
        "Other columns unchanged": unchanged_ok,
        "No duplicate timestamps": duplicates == 0,
        "Chronological order": chronological,
    }

    failures = sum(not result for result in checks.values())
    total_failures += failures
    total_rows += len(corrected)

    print(f"\nTIMEFRAME: {timeframe}")
    print("-" * 100)

    for name, result in checks.items():
        print(f"{name}: {'PASS' if result else 'FAIL'}")

    print("Rows:", len(corrected))
    print("Duplicate timestamps:", duplicates)

print("\n" + "=" * 100)
print("TOTAL ROWS VALIDATED:", total_rows)
print("TOTAL FAILED CHECKS:", total_failures)

if total_failures == 0:
    print("RESULT: ALL VALIDATION CHECKS PASSED")
else:
    print("RESULT: INVESTIGATION REQUIRED")

print("=" * 100)