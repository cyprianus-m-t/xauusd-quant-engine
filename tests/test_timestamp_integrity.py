
from pathlib import Path

import pandas as pd
import pytest
import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]

SETTINGS_FILE = PROJECT_ROOT / "config" / "settings.yaml"

PROCESSED_DIRECTORY = PROJECT_ROOT / "data" / "processed"

TIMEFRAMES = [
    "MN1",
    "W1",
    "D1",
    "H4",
    "H1",
    "M15",
    "M5",
]


def load_broker_timezone():
    with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
        settings = yaml.safe_load(file)

    return settings["data"]["broker_timezone"]


@pytest.mark.parametrize("timeframe", TIMEFRAMES)
def test_timestamp_integrity(timeframe):

    file_path = (
        PROCESSED_DIRECTORY
        / f"XAUUSDc_{timeframe}_utc.csv"
    )

    assert file_path.exists(), (
        f"Dataset not found: {file_path}"
    )

    df = pd.read_csv(file_path)

    assert "broker_timestamp" in df.columns
    assert "timestamp" in df.columns

    broker_time = pd.to_datetime(
        df["broker_timestamp"],
        errors="coerce",
    )

    utc_time = pd.to_datetime(
        df["timestamp"],
        utc=True,
        errors="coerce",
    )

    assert broker_time.notna().all(), (
        f"{timeframe}: Invalid broker timestamps found."
    )

    assert utc_time.notna().all(), (
        f"{timeframe}: Invalid UTC timestamps found."
    )

    timezone = load_broker_timezone()

    localized_time = broker_time.dt.tz_localize(
        timezone,
        ambiguous="NaT",
        nonexistent="NaT",
    )

    assert localized_time.notna().all(), (
        f"{timeframe}: Ambiguous or nonexistent "
        "broker timestamps found."
    )

    expected_utc = localized_time.dt.tz_convert("UTC")

    assert (expected_utc == utc_time).all(), (
        f"{timeframe}: Broker-to-UTC conversion mismatch."
    )

    assert utc_time.is_monotonic_increasing, (
        f"{timeframe}: Timestamps are not chronological."
    )

    assert not utc_time.duplicated().any(), (
        f"{timeframe}: Duplicate UTC timestamps found."
    )

    print(
        f"\n{timeframe}: Timestamp integrity PASSED "
        f"({len(df):,} candles)"
    )
