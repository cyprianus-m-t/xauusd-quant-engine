
"""
Historical Data Collector
==========================

Retrieves completed historical candles from MetaTrader 5.

Research only. No trading or order execution.

Timestamp policy:
- Preserve the original MT5 Unix epoch.
- Convert MT5 epoch directly to canonical UTC.
- Derive broker-local clock separately using an IANA timezone.
- Treat Europe/Helsinki as a provisional broker-time assumption.
- Never overwrite existing historical CSV files.
"""

import logging
import math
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


BARS_PER_YEAR = {
    "MN1": 12,
    "W1": 53,
    "D1": 260,
    "H4": 1560,
    "H1": 6240,
    "M15": 24960,
    "M5": 74880,
}


# Provisional assumption. Historical broker timezone policy
# has not yet been independently verified.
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

    def epoch_to_broker_time(self, epoch):
        """
        Convert an MT5 UTC epoch into a broker-local clock reading.

        The returned value is timezone-naive for compatibility
        with existing session-analysis tools.

        The timezone assumption remains provisional.
        """

        converted = pd.to_datetime(
            epoch,
            unit="s",
            utc=True,
        )

        if isinstance(converted, pd.Series):

            return (
                converted
                .dt.tz_convert(self.broker_timezone)
                .dt.tz_localize(None)
            )

        return (
            converted
            .tz_convert(self.broker_timezone)
            .tz_localize(None)
        )

    # -----------------------------------------------------
    # CONVERT MT5 RATES INTO DATAFRAME
    # -----------------------------------------------------

    def rates_to_dataframe(self, rates):
        """
        Convert MT5 rates into a DataFrame.

        Preserve the original MT5 epoch in mt5_time.

        Generate canonical UTC directly from that epoch.
        Derive broker_timestamp independently.
        """

        if rates is None or len(rates) == 0:

            raise ValueError(
                "MT5 returned no historical candles. "
                f"MT5 error: {mt5.last_error()}"
            )

        df = pd.DataFrame(rates)

        # Preserve the original MT5 Unix epoch.
        df["mt5_time"] = df["time"].astype("int64")

        # Canonical UTC timestamp directly from the epoch.
        df["timestamp"] = pd.to_datetime(
            df["mt5_time"],
            unit="s",
            utc=True,
        )

        # Derive provisional broker-local clock separately.
        df["broker_timestamp"] = self.epoch_to_broker_time(
            df["mt5_time"]
        )

        # Standardise MT5 column names.
        df = df.rename(
            columns={
                "tick_volume": "volume",
                "spread": "spread_points",
            }
        )

        # Original values remain preserved in mt5_time.
        df = df.drop(
            columns=["time"],
        )

        return df

    # -----------------------------------------------------
    # IDENTIFY CURRENT FORMING CANDLE
    # -----------------------------------------------------

    def get_current_candle_open_epoch(self, timeframe):
        """
        Return the current candle's original MT5 Unix epoch.
        """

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

        return int(rates[0]["time"])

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

        # Position 0 = forming candle.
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

        df = self.rates_to_dataframe(rates)

        current_bar_open_epoch = (
            self.get_current_candle_open_epoch(timeframe)
        )

        # Exclude the current forming candle.
        if self.exclude_forming_candle:

            df = df[
                df["mt5_time"] < current_bar_open_epoch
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

        # Verify UTC against original MT5 epoch.
        expected_utc = pd.to_datetime(
            df["mt5_time"],
            unit="s",
            utc=True,
        )

        if not (df["timestamp"] == expected_utc).all():

            raise ValueError(
                "UTC timestamp does not match original MT5 epoch."
            )

        self.validate_ohlc(df)

        latest_mt5_epoch = int(
            df["mt5_time"].iloc[-1]
        )

        if latest_mt5_epoch >= current_bar_open_epoch:

            raise ValueError(
                "Forming candle detected in completed dataset."
            )

        # Reporting timestamps.
        first_broker_time = df["broker_timestamp"].iloc[0]
        latest_broker_time = df["broker_timestamp"].iloc[-1]
        latest_utc_time = df["timestamp"].iloc[-1]

        current_bar_open_utc = pd.to_datetime(
            current_bar_open_epoch,
            unit="s",
            utc=True,
        )

        current_bar_open_broker = self.epoch_to_broker_time(
            current_bar_open_epoch
        )

        # -------------------------------------------------
        # OUTPUT PATHS
        # -------------------------------------------------

        raw_file = (
            self.raw_directory
            / f"{self.symbol}_{timeframe_name}_mt5_epoch.csv"
        )

        processed_file = (
            self.processed_directory
            / f"{self.symbol}_{timeframe_name}_utc.csv"
        )

        # Never overwrite existing datasets.
        if raw_file.exists():

            raise FileExistsError(
                f"Refusing to overwrite existing raw dataset: {raw_file}"
            )

        if processed_file.exists():

            raise FileExistsError(
                f"Refusing to overwrite existing UTC dataset: {processed_file}"
            )

        # -------------------------------------------------
        # SAVE DATASETS
        # -------------------------------------------------

        df.to_csv(
            raw_file,
            index=False,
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

        print("First broker timestamp:", first_broker_time)
        print("Last broker timestamp:", latest_broker_time)
        print("Last UTC timestamp:", latest_utc_time)

        print(
            "Current broker candle opens:",
            current_bar_open_broker,
        )

        print(
            "Current UTC candle opens:",
            current_bar_open_utc,
        )

        print("Duplicates removed:", duplicates_removed)

        print("Original MT5 epoch preserved: PASSED")
        print("UTC epoch conversion: PASSED")
        print("OHLC validation: PASSED")
        print("Chronological validation: PASSED")
        print("Forming candle excluded: PASSED")

        print("Raw file:", raw_file)
        print("UTC file:", processed_file)

        return df

    # -----------------------------------------------------
    # CONTROLLED HISTORICAL SAMPLE COLLECTION
    # -----------------------------------------------------

    def collect_sample(self, timeframe_name, number_of_candles=20):
        """
        Collect a limited sample of completed historical candles.

        Intended for controlled validation.

        Does not change the configured full-history collection.
        """

        if timeframe_name not in TIMEFRAME_MAP:

            raise ValueError(
                f"Unsupported timeframe: {timeframe_name}"
            )

        if number_of_candles < 1:

            raise ValueError(
                "number_of_candles must be at least 1."
            )

        timeframe = TIMEFRAME_MAP[timeframe_name]

        with MT5Connector(
            self.symbol
        ).session():

            rates = mt5.copy_rates_from_pos(
                self.symbol,
                timeframe,
                1,
                number_of_candles,
            )

            if rates is None or len(rates) == 0:

                raise RuntimeError(
                    f"No sample data returned. "
                    f"MT5 error: {mt5.last_error()}"
                )

            df = self.rates_to_dataframe(rates)

            current_bar_epoch = (
                self.get_current_candle_open_epoch(timeframe)
            )

            # Exclude forming candles.
            df = df[
                df["mt5_time"] < current_bar_epoch
            ].copy()

            if df.empty:

                raise ValueError(
                    "No completed candles available in sample."
                )

            df = df.drop_duplicates(
                subset=["timestamp"],
                keep="last",
            )

            df = df.sort_values(
                "timestamp"
            ).reset_index(drop=True)

            # Validate sample data.
            self.validate_ohlc(df)

            expected_utc = pd.to_datetime(
                df["mt5_time"],
                unit="s",
                utc=True,
            )

            if not (df["timestamp"] == expected_utc).all():

                raise ValueError(
                    "Sample UTC timestamps do not match MT5 epochs."
                )

            if df["mt5_time"].iloc[-1] >= current_bar_epoch:

                raise ValueError(
                    "Sample contains a forming candle."
                )

            # Output paths.
            raw_file = (
                self.raw_directory
                / f"{self.symbol}_{timeframe_name}_sample_mt5_epoch.csv"
            )

            processed_file = (
                self.processed_directory
                / f"{self.symbol}_{timeframe_name}_sample_utc.csv"
            )

            # Never overwrite existing datasets.
            if raw_file.exists() or processed_file.exists():

                raise FileExistsError(
                    "Sample output already exists. "
                    "Refusing to overwrite existing files."
                )

            # Save sample datasets.
            df.to_csv(
                raw_file,
                index=False,
            )

            df.to_csv(
                processed_file,
                index=False,
            )

            # Report.
            print("\nCONTROLLED SAMPLE COLLECTION")

            print("Symbol:", self.symbol)
            print("Timeframe:", timeframe_name)
            print("Candles saved:", len(df))

            print(
                "First UTC timestamp:",
                df["timestamp"].iloc[0],
            )

            print(
                "Last UTC timestamp:",
                df["timestamp"].iloc[-1],
            )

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
