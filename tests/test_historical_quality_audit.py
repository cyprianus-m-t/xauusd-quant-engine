
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports"

EXPECTED_COUNTS = {
    "H4": 1,
    "H1": 1,
    "M15": 12,
    "M5": 9,
}


def test_historical_quality_counts():

    summary_file = (
        REPORT_DIR / "historical_quality_summary.csv"
    )

    assert summary_file.exists()

    summary = pd.read_csv(summary_file)

    for timeframe, expected_count in EXPECTED_COUNTS.items():

        row = summary[
            summary["timeframe"] == timeframe
        ]

        assert len(row) == 1

        actual_count = int(
            row.iloc[0]["low_activity_records"]
        )

        assert actual_count == expected_count


def test_raw_datasets_are_preserved():

    data_dir = ROOT / "data" / "raw"

    for timeframe in EXPECTED_COUNTS:

        file_path = (
            data_dir /
            f"XAUUSDc_{timeframe}_broker_time.csv"
        )

        assert file_path.exists()

        data = pd.read_csv(file_path)

        assert len(data) > 0

        assert "broker_timestamp" in data.columns
