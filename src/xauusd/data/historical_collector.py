
"""
Historical Data Collector
==========================

Retrieves completed historical candles from MetaTrader 5.

Research only. No trading or order execution.

Timestamp policy:
- Preserve the original broker clock timestamp.
- Convert broker timestamps to canonical UTC.
- Use an IANA timezone with seasonal DST rules.
- Never overwrite the previous historical CSV files.
"""

import logging
import math
from datetime import datetime, timezone
from pathlib import Path

import MetaTrader5 as mt5
import pandas as pd

from src.xauusd.config import load_config
from src.xauusd.data.mt5_connector import MT5Connector


logger = logging.getLogger(__name__)


TIMEFRAME_MAP = {
    "MN1": mt5.TIMEFRAME_MN1,
    "W1": mt5.TIMEFRAME_W1,
    "D1": mt5.TIMEFRAME_D1,
    "H4": mt5.TIMEFRAME_H4,
    "H1": mt5.TIMEFRAME_H1,
    "M15": mt5.TIMEFRAME_M15,
    "M5": mt5.TIMEFRAME_M5,
}

# Approximate trading bars per year.
# Extra retrieval capacity is added below.
BARS_PER_YEAR = {
    "MN1": 12,
    "W1": 53,
    "D1": 260,
    "H4": 1560,
    "H1": 6240,
    "M15": 24960,
    "M5": 74880,
}

# Working assumption based on observed HFM server-clock behaviour.
# Verify this against HFM's historical server-time policy.
BROKER_TIMEZONE = "Europe/Helsinki"


class HistoricalDataCollector:

    def __init__(self):

        self.config = load_config()

        self.symbol = self.config["broker"]["symbol"]

        project_root = Path(__file__).resolve().parents[3]

        self.raw_directory = (
            project_root
            / self.config["storage"]["raw_directory"]
        )

        self.processed_directory = (
            project_root
            / self.config["storage"]["processed_directory"]
        )

        self.raw_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.processed_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.exclude_forming_candle = (
            self.config["data"].get(
                "exclude_forming_candle",
                True,
            )
        )

        self.broker_timezone = (
            self.config["data"].get(
                "broker_timezone",
                BROKER_TIMEZONE,
            )
        )

    # -----------------------------------------------------
    # CONVERT MT5 EPOCH TO BROKER CLOCK READING
    # -----------------------------------------------------

    @staticmethod
    def epoch_to_broker_time(epoch):

        converted = pd.to_datetime(
            epoch,
            unit="s",
            utc=True,
        )

        if isinstance(converted, pd.Series):
            return converted.dt.tz_localize(None)

        return converted.tz_localize(None)


    # -----------------------------------------------------
    # CONVERT BROKER CLOCK TO UTC
    # -----------------------------------------------------

    def broker_time_to_utc(self, broker_times):

        localized = broker_times.dt.tz_localize(
            self.broker_timezone,
            ambiguous="NaT",
            nonexistent="NaT",
        )

        if localized.isna().any():

            raise ValueError(
                "Timezone conversion produced ambiguous or "
                "nonexistent timestamps. Historical broker "
                "timezone rules must be investigated."
            )

        return localized.dt.tz_convert("UTC")

    # -----------------------------------------------------
    # CONVERT MT5 RATES INTO DATAFRAME
    # -----------------------------------------------------

    def rates_to_dataframe(self, rates):

        if rates is None or len(rates) == 0:

            raise ValueError(
                "MT5 returned no historical candles. "
                f"MT5 error: {mt5.last_error()}"
            )

        df = pd.DataFrame(rates)

        df["broker_timestamp"] = (
            self.epoch_to_broker_time(df["time"])
        )

        df["timestamp"] = (
            self.broker_time_to_utc(
                df["broker_timestamp"]
            )
        )

        df = df.rename(
            columns={
                "tick_volume": "volume",
                "spread": "spread_points",
            }
        )

        df = df.drop(
            columns=["time"],
        )

        return df

    # -----------------------------------------------------
    # IDENTIFY CURRENT FORMING CANDLE
    # -----------------------------------------------------

    def get_current_candle_open(self, timeframe):

        rates = mt5.copy_rates_from_pos(
            self.symbol,
            timeframe,
            0,
            1,
        )

        if rates is None or len(rates) == 0:

            raise RuntimeError(
                "Could not retrieve current candle. "
                f"MT5 error: {mt5.last_error()}"
            )

        return self.epoch_to_broker_time(
            rates[0]["time"]
        )

    # -----------------------------------------------------
    # OHLC VALIDATION
    # -----------------------------------------------------

    @staticmethod
    def validate_ohlc(df):

        columns = [
            "open",
            "high",
            "low",
            "close",
        ]

        for column in columns:

            if column not in df.columns:

                raise ValueError(
                    f"Missing OHLC column: {column}"
                )

            if df[column].isna().any():

                raise ValueError(
                    f"Missing values in {column}."
                )

        invalid_high = (
            df["high"]
            < df[["open", "close", "low"]].max(axis=1)
        )

        invalid_low = (
            df["low"]
            > df[["open", "close", "high"]].min(axis=1)
        )

        invalid_prices = (
            (df[columns] <= 0).any(axis=1)
        )

        invalid_rows = (
            invalid_high
            | invalid_low
            | invalid_prices
        )

        if invalid_rows.any():

            raise ValueError(
                f"OHLC validation failed: "
                f"{int(invalid_rows.sum())} invalid candles."
            )

        return True

    # -----------------------------------------------------
    # COLLECT ONE TIMEFRAME
    # -----------------------------------------------------

    def collect_timeframe(self, timeframe_name, years):

        print(
            f"\n{'=' * 55}"
            f"\nCOLLECTING {timeframe_name}"
            f"\n{'=' * 55}"
        )

        if timeframe_name not in TIMEFRAME_MAP:

            raise ValueError(
                f"Unsupported timeframe: {timeframe_name}"
            )

        timeframe = TIMEFRAME_MAP[timeframe_name]

        collection_time = datetime.now(timezone.utc)

        # Calculate a generous historical bar count.
        requested_bars = math.ceil(
            years
            * BARS_PER_YEAR[timeframe_name]
            * 1.10
        )

        requested_bars = min(
            requested_bars,
            100000,
        )

        # Position 0 = currently forming candle.
        # Position 1 = latest completed candle.
        start_position = 1

        rates = mt5.copy_rates_from_pos(
            self.symbol,
            timeframe,
            start_position,
            requested_bars,
        )

        if rates is None or len(rates) == 0:

            raise RuntimeError(
                f"MT5 returned no data for {timeframe_name}. "
                f"Error: {mt5.last_error()}"
            )

        # Convert to UTC while preserving broker timestamps.
        df = self.rates_to_dataframe(rates)

        # Identify current forming candle in broker time.
        current_bar_open = (
            self.get_current_candle_open(timeframe)
        )

        # Safety filter: exclude current candle.
        if self.exclude_forming_candle:

            df = df[
                df["broker_timestamp"] < current_bar_open
            ].copy()

        if df.empty:

            raise ValueError(
                f"No completed candles found for {timeframe_name}."
            )

        # Remove duplicate UTC timestamps.
        original_count = len(df)

        df = df.drop_duplicates(
            subset=["timestamp"],
            keep="last",
        )

        duplicates_removed = (
            original_count - len(df)
        )

        # Sort chronologically.
        df = df.sort_values(
            "timestamp"
        ).reset_index(drop=True)

        # Validate timestamps.
        if df["timestamp"].isna().any():

            raise ValueError(
                "Missing timestamps detected."
            )

        if not df["timestamp"].is_monotonic_increasing:

            raise ValueError(
                f"Chronological validation failed: {timeframe_name}"
            )

        if df["timestamp"].duplicated().any():

            raise ValueError(
                f"Duplicate UTC timestamps remain: {timeframe_name}"
            )

        # Validate prices.
        self.validate_ohlc(df)

        # The latest collected candle must be completed.
        latest_broker_time = df["broker_timestamp"].iloc[-1]

        if latest_broker_time >= current_bar_open:

            raise ValueError(
                "Forming candle detected in completed dataset."
            )

        # -------------------------------------------------
        # SAVE RAW BROKER-TIME DATA
        # -------------------------------------------------

        raw_file = (
            self.raw_directory
            / f"{self.symbol}_{timeframe_name}_broker_time.csv"
        )

        df.to_csv(
            raw_file,
            index=False,
        )

        # -------------------------------------------------
        # SAVE CANONICAL UTC DATA
        # -------------------------------------------------

        processed_file = (
            self.processed_directory
            / f"{self.symbol}_{timeframe_name}_utc.csv"
        )

        df.to_csv(
            processed_file,
            index=False,
        )

        # -------------------------------------------------
        # COLLECTION REPORT
        # -------------------------------------------------

        print("\nDATASET SUMMARY")

        print("Symbol:", self.symbol)
        print("Timeframe:", timeframe_name)
        print("Requested years:", years)
        print("Requested bars:", requested_bars)
        print("Returned bars:", len(df))

        print(
            "First broker timestamp:",
            df["broker_timestamp"].iloc[0],
        )

        print(
            "Last broker timestamp:",
            latest_broker_time,
        )

        print(
            "Last UTC timestamp:",
            df["timestamp"].iloc[-1],
        )

        print(
            "Current broker candle opens:",
            current_bar_open,
        )

        print(
            "Duplicates removed:",
            duplicates_removed,
        )

        print("OHLC validation: PASSED")
        print("Chronological validation: PASSED")
        print("Forming candle excluded: PASSED")

        print("Raw file:", raw_file)
        print("UTC file:", processed_file)

        return df

    # -----------------------------------------------------
    # COLLECT ALL CONFIGURED TIMEFRAMES
    # -----------------------------------------------------

    def collect_all(self):

        timeframe_settings = (
            self.config["data"]["timeframes"]
        )

        results = {}

        with MT5Connector(
            self.symbol
        ).session():

            for timeframe_name, details in (
                timeframe_settings.items()
            ):

                try:

                    df = self.collect_timeframe(
                        timeframe_name,
                        details["years"],
                    )

                    results[timeframe_name] = df

                except Exception:

                    logger.exception(
                        "Collection failed for %s",
                        timeframe_name,
                    )

                    raise

        return results


if __name__ == "__main__":

    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s:%(name)s:%(message)s",
    )

    collector = HistoricalDataCollector()

    datasets = collector.collect_all()

    print("\n" + "=" * 55)
    print("HISTORICAL COLLECTION COMPLETED")
    print("=" * 55)

    for timeframe, df in datasets.items():

        print(
            f"{timeframe}: {len(df):,} candles"
        )
