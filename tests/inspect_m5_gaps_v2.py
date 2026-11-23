
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATA_DIRECTORY = (
    PROJECT_ROOT / "data" / "processed_utc_v2"
)

TIMEFRAME = "M5"
EXPECTED_INTERVAL = pd.Timedelta(minutes=5)


def inspect_m5_gaps():

    file_path = (
        DATA_DIRECTORY
        / f"XAUUSDc_{TIMEFRAME}_utc.csv"
    )

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    df = pd.read_csv(file_path)

    timestamps = pd.to_datetime(
        df["timestamp"],
        utc=True,
        errors="coerce",
    ).dropna().sort_values().reset_index(drop=True)

    differences = timestamps.diff()

    gaps = differences[
        differences > EXPECTED_INTERVAL
    ]

    print("\n" + "=" * 65)
    print("M5 HISTORICAL GAP INSPECTION — EPOCH V2")
    print("=" * 65)

    print(f"Dataset: {file_path}")
    print(f"Total records: {len(timestamps)}")
    print(f"Expected interval: {EXPECTED_INTERVAL}")
    print(f"Gaps found: {len(gaps)}")

    if gaps.empty:
        print("\nNo gaps found.")
        return

    print("\nGap duration distribution:")

    distribution = gaps.value_counts().sort_index()

    for duration, count in distribution.items():
        print(f"{str(duration):>20} : {count}")

    print("\nLargest 20 gaps:")

    largest = gaps.nlargest(20)

    for index, duration in largest.items():

        previous = timestamps.iloc[index - 1]
        following = timestamps.iloc[index]

        print(
            f"{previous} -> {following} "
            f"| Gap: {duration}"
        )


if __name__ == "__main__":
    inspect_m5_gaps()
