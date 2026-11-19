
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIRECTORY = PROJECT_ROOT / "data" / "processed"

TIMEFRAMES = {
    "H1": {
        "interval": pd.Timedelta(hours=1),
        "normal": [
            ("23:00", "01:00"),
            ("22:00", "00:00"),
        ],
    },
    "M15": {
        "interval": pd.Timedelta(minutes=15),
        "normal": [
            ("23:45", "01:00"),
            ("22:45", "00:00"),
        ],
    },
    "M5": {
        "interval": pd.Timedelta(minutes=5),
        "normal": [
            ("23:55", "01:00"),
            ("22:55", "00:00"),
        ],
    },
}


def inspect_exceptions():

    for timeframe, settings in TIMEFRAMES.items():

        file_path = (
            DATA_DIRECTORY
            / f"XAUUSDc_{timeframe}_utc.csv"
        )

        df = pd.read_csv(file_path)

        timestamps = (
            pd.to_datetime(
                df["broker_timestamp"],
                errors="coerce",
            )
            .dropna()
            .sort_values()
            .reset_index(drop=True)
        )

        gaps = pd.DataFrame({
            "previous": timestamps.shift(1),
            "following": timestamps,
            "duration": timestamps.diff(),
        })

        gaps = gaps[
            (gaps["duration"] > settings["interval"])
            & (gaps["duration"] <= pd.Timedelta(hours=24))
        ].copy()

        gaps["previous_time"] = (
            gaps["previous"].dt.strftime("%H:%M")
        )

        gaps["following_time"] = (
            gaps["following"].dt.strftime("%H:%M")
        )

        normal_patterns = settings["normal"]

        exceptions = gaps[
            ~gaps.apply(
                lambda row: (
                    row["previous_time"],
                    row["following_time"],
                ) in normal_patterns,
                axis=1,
            )
        ]

        print("\n" + "=" * 75)
        print(f"TIMEFRAME: {timeframe}")
        print(f"Exceptional gaps: {len(exceptions)}")

        if exceptions.empty:
            print("No exceptional gaps found.")
            continue

        for _, row in exceptions.iterrows():

            print(
                f"{row['previous']} -> {row['following']} "
                f"| Gap: {row['duration']} "
                f"| Previous weekday: "
                f"{row['previous'].day_name()}"
            )


if __name__ == "__main__":
    inspect_exceptions()
