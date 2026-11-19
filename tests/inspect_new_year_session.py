from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"

TIMEFRAMES = ["H4", "H1", "M15", "M5"]

START = pd.Timestamp("2025-12-31 00:00:00")
END = pd.Timestamp("2026-01-03 00:00:00")


def main():

    for timeframe in TIMEFRAMES:

        file_path = (
            DATA_DIR /
            f"XAUUSDc_{timeframe}_broker_time.csv"
        )

        data = pd.read_csv(file_path)

        data["broker_timestamp"] = pd.to_datetime(
            data["broker_timestamp"]
        )

        selected = data[
            (data["broker_timestamp"] >= START)
            & (data["broker_timestamp"] <= END)
        ]

        print("\n" + "=" * 70)
        print(f"NEW YEAR INVESTIGATION: {timeframe}")
        print("=" * 70)

        print(selected.to_string(index=False))


if __name__ == "__main__":
    main()