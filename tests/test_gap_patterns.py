
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIRECTORY = PROJECT_ROOT / "data" / "processed"

TIMEFRAMES = ["H1", "M15", "M5"]


def inspect_gap_patterns():

    for timeframe in TIMEFRAMES:

        file_path = (
            DATA_DIRECTORY
            / f"XAUUSDc_{timeframe}_utc.csv"
        )

        df = pd.read_csv(file_path)

        timestamps = (
            pd.to_datetime(df["broker_timestamp"], errors="coerce")
            .dropna()
            .sort_values()
            .reset_index(drop=True)
        )

        differences = timestamps.diff()

        gaps = pd.DataFrame({
            "previous": timestamps.shift(1),
            "following": timestamps,
            "duration": differences,
        })

        gaps = gaps[
            (gaps["duration"] > differences.min())
            & (gaps["duration"] <= pd.Timedelta(hours=24))
        ].copy()

        gaps["previous_time"] = gaps["previous"].dt.strftime("%H:%M")
        gaps["following_time"] = gaps["following"].dt.strftime("%H:%M")
        gaps["weekday"] = gaps["previous"].dt.day_name()

        print("\n" + "=" * 70)
        print(f"TIMEFRAME: {timeframe}")
        print(f"Total gaps: {len(gaps)}")

        print("\nMOST COMMON GAP TRANSITIONS:")

        transitions = (
            gaps.groupby(
                ["duration", "previous_time", "following_time"]
            )
            .size()
            .sort_values(ascending=False)
            .head(20)
        )

        print(transitions.to_string())

        print("\nGAPS BY WEEKDAY:")

        print(
            gaps["weekday"]
            .value_counts()
            .to_string()
        )


if __name__ == "__main__":
    inspect_gap_patterns()
