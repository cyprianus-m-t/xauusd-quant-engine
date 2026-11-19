
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

SOURCE = ROOT / "reports" / "low_activity_candles.csv"


def main():

    data = pd.read_csv(SOURCE)

    data["broker_timestamp"] = pd.to_datetime(
        data["broker_timestamp"]
    )

    events = (
        data.groupby("broker_timestamp")
        .agg(
            timeframes=("timeframe", lambda x: ", ".join(sorted(x))),
            timeframe_count=("timeframe", "nunique"),
            price=("close", "first"),
            volume=("volume", "min"),
            spread_points=("spread_points", "first"),
        )
        .reset_index()
        .sort_values("broker_timestamp")
    )

    print("=" * 70)
    print("DISTINCT LOW-ACTIVITY EVENT INVESTIGATION")
    print("=" * 70)

    print(f"Timeframe-specific records: {len(data)}")
    print(f"Distinct timestamps: {len(events)}")

    print("\nAll distinct events:")
    print(events.to_string(index=False))

    print("\nEvents represented in multiple timeframes:")

    multiple = events[events["timeframe_count"] > 1]

    if multiple.empty:
        print("None")
    else:
        print(multiple.to_string(index=False))


if __name__ == "__main__":
    main()
