
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIRECTORY = PROJECT_ROOT / "data" / "processed"

TIMEFRAMES = {
    "H4": pd.Timedelta(hours=4),
    "H1": pd.Timedelta(hours=1),
    "M15": pd.Timedelta(minutes=15),
    "M5": pd.Timedelta(minutes=5),
}


def inspect_intraday_gaps():

    for timeframe, expected_interval in TIMEFRAMES.items():

        file_path = (
            DATA_DIRECTORY
            / f"XAUUSDc_{timeframe}_utc.csv"
        )

        df = pd.read_csv(file_path)

        timestamps = pd.to_datetime(
            df["broker_timestamp"],
            errors="coerce",
        ).dropna().sort_values().reset_index(drop=True)

        differences = timestamps.diff()

        gaps = differences[
            (differences > expected_interval)
            & (differences <= pd.Timedelta(hours=24))
        ]

        print("\n" + "=" * 65)
        print(f"TIMEFRAME: {timeframe}")
        print(f"Intraday gaps found: {len(gaps)}")

        if gaps.empty:
            print("No intraday gaps found.")
            continue

        print("\nGap duration distribution:")

        distribution = gaps.value_counts().sort_index()

        for duration, count in distribution.items():
            print(f"{str(duration):>15} : {count}")

        print("\nLargest 15 intraday gaps:")

        largest = gaps.nlargest(15)

        for index, duration in largest.items():

            previous = timestamps.iloc[index - 1]
            following = timestamps.iloc[index]

            print(
                f"{previous} -> {following} "
                f"| Gap: {duration}"
            )


if __name__ == "__main__":
    inspect_intraday_gaps()
