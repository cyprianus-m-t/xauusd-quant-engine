
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"
REPORT_DIR = ROOT / "reports"

TIMEFRAMES = ["H4", "H1", "M15", "M5"]

MAX_TICK_VOLUME = 2


def main():

    all_results = []

    for timeframe in TIMEFRAMES:

        file_path = (
            DATA_DIR /
            f"XAUUSDc_{timeframe}_broker_time.csv"
        )

        data = pd.read_csv(file_path)

        data["broker_timestamp"] = pd.to_datetime(
            data["broker_timestamp"]
        )

        flat = (
            (data["open"] == data["high"])
            & (data["high"] == data["low"])
            & (data["low"] == data["close"])
        )

        low_volume = data["volume"] <= MAX_TICK_VOLUME

        suspicious = data[flat & low_volume].copy()

        suspicious["timeframe"] = timeframe

        all_results.append(suspicious)

        print("\n" + "=" * 60)
        print(f"LOW-ACTIVITY CANDLE ANALYSIS: {timeframe}")
        print("=" * 60)

        print(f"Dataset records: {len(data)}")
        print(f"Flat candles: {flat.sum()}")
        print(f"Low-volume candles: {low_volume.sum()}")
        print(f"Flat + low-volume candles: {len(suspicious)}")

    report = pd.concat(all_results, ignore_index=True)

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = (
        REPORT_DIR / "low_activity_candles.csv"
    )

    report.to_csv(output_file, index=False)

    print("\n" + "=" * 60)
    print("HISTORICAL LOW-ACTIVITY SUMMARY")
    print("=" * 60)

    print(f"Total flagged records: {len(report)}")

    if not report.empty:

        print("\nBreakdown by timeframe:")

        print(
            report["timeframe"]
            .value_counts()
            .sort_index()
            .to_string()
        )

        print("\nFirst 20 flagged records:")

        print(
            report[
                [
                    "timeframe",
                    "broker_timestamp",
                    "open",
                    "high",
                    "low",
                    "close",
                    "volume",
                    "spread_points",
                ]
            ]
            .head(20)
            .to_string(index=False)
        )

    print(f"\nReport saved to: {output_file}")


if __name__ == "__main__":
    main()
