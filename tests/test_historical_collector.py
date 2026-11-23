
import pandas as pd

from src.xauusd.data.historical_collector import (
    HistoricalDataCollector,
)


def test_mt5_epoch_is_preserved_and_converted_correctly():

    mt5_epoch = 1795218000

    rates = [
        {
            "time": mt5_epoch,
            "open": 3525.88,
            "high": 3527.66,
            "low": 3525.29,
            "close": 3526.21,
            "tick_volume": 100,
            "spread": 27,
            "real_volume": 0,
        }
    ]

    collector = HistoricalDataCollector()

    df = collector.rates_to_dataframe(rates)

    # Original MT5 epoch must be preserved.
    assert "mt5_time" in df.columns
    assert df.loc[0, "mt5_time"] == mt5_epoch

    # Canonical timestamp must represent the original epoch in UTC.
    expected_utc = pd.Timestamp(
        "2026-11-20 23:40:00",
        tz="UTC",
    )

    actual_utc = pd.Timestamp(df.loc[0, "timestamp"])

    assert actual_utc == expected_utc

    # Broker clock is derived separately using the configured
    # provisional broker timezone.
    expected_broker_time = pd.Timestamp(
        "2026-11-21 01:40:00"
    )

    actual_broker_time = pd.Timestamp(
        df.loc[0, "broker_timestamp"]
    )

    assert actual_broker_time == expected_broker_time
