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

        period = data[
            (data["broker_timestamp"] >= START)
            & (data["broker_timestamp"] < END)
        ].copy()

        flat = (
            (period["open"] == period["high"])
            & (period["high"] == period["low"])
            & (period["low"] == period["close"])
        )

        low_volume = period["volume"] <= 2

        suspicious = period[flat & low_volume]

        print("\n" + "=" * 60)
        print(f"NEW YEAR LOW-ACTIVITY ANALYSIS: {timeframe}")
        print("=" * 60)

        print(f"Total records: {len(period)}")
        print(f"Flat candles: {flat.sum()}")
        print(f"Records with tick volume <= 2: {low_volume.sum()}")
        print(f"Flat + low-volume records: {len(suspicious)}")

        if not suspicious.empty:
            print("\nMatching records:")
            print(
                suspicious[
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