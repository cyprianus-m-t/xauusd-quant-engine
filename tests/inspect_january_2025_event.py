
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"

TARGET = pd.Timestamp("2025-01-09 23:45:00")

START = TARGET - pd.Timedelta(hours=2)
END = TARGET + pd.Timedelta(hours=2)


def main():

    for timeframe in ["H1", "M15", "M5"]:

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
        ].copy()

        print("\n" + "=" * 75)
        print(f"JANUARY 9, 2025 EVENT: {timeframe}")
        print("=" * 75)

        print(
            selected[
                [
                    "broker_timestamp",
                    "open",
                    "high",
                    "low",
                    "close",
                    "volume",
                    "spread_points",
                ]
            ].to_string(index=False)
        )


if __name__ == "__main__":
    main()
