
from pathlib import Path

import pandas as pd

from src.xauusd.data.quality_flags import flag_low_activity


ROOT = Path(__file__).resolve().parents[1]

# Audit the new epoch-preserving dataset.
DATA_DIR = ROOT / "data" / "raw_epoch_v2"

# Keep new audit results separate from previous reports.
REPORT_DIR = ROOT / "reports" / "epoch_v2"

TIMEFRAMES = ["M5"]


def main():

    summaries = []

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    for timeframe in TIMEFRAMES:

        file_path = (
            DATA_DIR
            / f"XAUUSDc_{timeframe}_mt5_epoch.csv"
        )

        if not file_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {file_path}"
            )

        data = pd.read_csv(file_path)

        flagged = flag_low_activity(data)

        count = int(
            flagged["is_low_activity"].sum()
        )

        summaries.append({
            "timeframe": timeframe,
            "total_records": len(flagged),
            "flat_candles": int(
                flagged["is_flat_candle"].sum()
            ),
            "low_volume_candles": int(
                flagged["is_low_volume"].sum()
            ),
            "low_activity_records": count,
        })

        output_file = (
            REPORT_DIR
            / f"XAUUSDc_{timeframe}_quality_audit.csv"
        )

        flagged.to_csv(
            output_file,
            index=False,
        )

        print(
            f"{timeframe}: {count} low-activity records "
            f"out of {len(flagged)}"
        )

    summary = pd.DataFrame(summaries)

    summary_file = (
        REPORT_DIR
        / "historical_quality_summary.csv"
    )

    summary.to_csv(
        summary_file,
        index=False,
    )

    print("\nHISTORICAL QUALITY SUMMARY")
    print("=" * 55)
    print(summary.to_string(index=False))

    print(f"\nSummary saved to: {summary_file}")


if __name__ == "__main__":
    main()
