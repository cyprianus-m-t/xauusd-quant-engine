
from pathlib import Path

import pandas as pd
import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIRECTORY = PROJECT_ROOT / "data" / "processed"

# Expected candle intervals.
TIMEFRAMES = {
    "MN1": None,
    "W1": pd.Timedelta(days=7),
    "D1": pd.Timedelta(days=1),
    "H4": pd.Timedelta(hours=4),
    "H1": pd.Timedelta(hours=1),
    "M15": pd.Timedelta(minutes=15),
    "M5": pd.Timedelta(minutes=5),
}


@pytest.mark.parametrize("timeframe", TIMEFRAMES)
def test_candle_gaps(timeframe):

    file_path = (
        PROCESSED_DIRECTORY
        / f"XAUUSDc_{timeframe}_utc.csv"
    )

    assert file_path.exists(), (
        f"Dataset not found: {file_path}"
    )

    df = pd.read_csv(file_path)

    timestamps = pd.to_datetime(
        df["timestamp"],
        utc=True,
        errors="coerce",
    )

    assert timestamps.notna().all(), (
        f"{timeframe}: Invalid timestamps found."
    )

    timestamps = timestamps.sort_values().reset_index(drop=True)

    assert len(timestamps) > 1, (
        f"{timeframe}: Not enough candles to test."
    )

    if TIMEFRAMES[timeframe] is None:
        print(
            f"\n{timeframe}: Monthly gaps require "
            "calendar-aware inspection."
        )
        return

    expected_interval = TIMEFRAMES[timeframe]

    differences = timestamps.diff().dropna()

    # Gaps greater than the expected interval.
    gaps = differences[differences > expected_interval]

    print(f"\n{'=' * 55}")
    print(f"TIMEFRAME: {timeframe}")
    print(f"Total candles: {len(timestamps):,}")
    print(f"Expected interval: {expected_interval}")
    print(f"Large time gaps found: {len(gaps)}")

    if not gaps.empty:

        print("\nLargest gaps:")

        largest_gaps = gaps.nlargest(10)

        for index, gap_duration in largest_gaps.items():

            previous_candle = timestamps.iloc[index - 1]
            next_candle = timestamps.iloc[index]

            print(
                f"Previous: {previous_candle} | "
                f"Next: {next_candle} | "
                f"Gap: {gap_duration}"
            )

    else:
        print("No gaps detected.")

    print(f"{'=' * 55}")

    # This is a diagnostic test, not a failure condition.
    assert timestamps.is_monotonic_increasing
