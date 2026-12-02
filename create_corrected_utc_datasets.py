from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw")
OUTPUT_DIR = Path("data/corrected_utc")

TIMEFRAMES = ["M5", "M15", "H1", "H4", "D1", "W1", "MN1"]

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 100)
print("CORRECTED UTC DATASET GENERATION")
print("=" * 100)

for timeframe in TIMEFRAMES:

    source_file = RAW_DIR / f"XAUUSDc_{timeframe}_broker_time.csv"
    output_file = OUTPUT_DIR / f"XAUUSDc_{timeframe}_utc_corrected.csv"

    if not source_file.exists():
        raise FileNotFoundError(f"Missing source file: {source_file}")

    if output_file.exists():
        raise FileExistsError(
            f"Output already exists. Refusing to overwrite: {output_file}"
        )

    df = pd.read_csv(source_file)

    if "broker_timestamp" not in df.columns:
        raise ValueError(f"Missing broker_timestamp in {source_file}")

    # The original collector stored UTC wall-clock time in this
    # column without timezone information.
    corrected_utc = pd.to_datetime(
        df["broker_timestamp"],
        utc=True,
        errors="raise"
    )

    if corrected_utc.isna().any():
        raise ValueError(f"Invalid timestamps found in {source_file}")

    df["timestamp"] = corrected_utc

    df.to_csv(output_file, index=False)

    print(f"\nTIMEFRAME: {timeframe}")
    print("Source rows:", len(df))
    print("Output:", output_file)
    print("First UTC timestamp:", df["timestamp"].iloc[0])
    print("Last UTC timestamp:", df["timestamp"].iloc[-1])

print("\n" + "=" * 100)
print("DATASET GENERATION COMPLETE")
print("=" * 100)