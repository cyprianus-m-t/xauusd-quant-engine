import MetaTrader5 as mt5
import pandas as pd

from src.xauusd.data.mt5_connector import MT5Connector


def main():
    connector = MT5Connector("XAUUSDc")

    with connector.session():

        print("\n========== MT5 COMPLETED H1 CANDLES ==========")

        rates = mt5.copy_rates_from_pos(
            "XAUUSDc",
            mt5.TIMEFRAME_H1,
            1,
            5
        )

        if rates is None or len(rates) == 0:
            raise RuntimeError(f"MT5 error: {mt5.last_error()}")

        mt5_df = pd.DataFrame(rates)

        mt5_df["timestamp"] = pd.to_datetime(
            mt5_df["time"],
            unit="s"
        )

        print(mt5_df[["timestamp", "open", "high", "low", "close"]].to_string(index=False))

        print("\n========== SAVED CSV ==========")

        csv_df = pd.read_csv("data/raw/XAUUSDc_H1.csv")

        csv_df["timestamp"] = pd.to_datetime(
            csv_df["timestamp"]
        ).dt.tz_localize(None)

        print(
            csv_df[["timestamp", "open", "high", "low", "close"]]
            .tail(5)
            .to_string(index=False)
        )

        print("\n========== COMPARISON ==========")

        saved_times = set(csv_df["timestamp"])

        for timestamp in mt5_df["timestamp"]:
            print(
                timestamp,
                "PRESENT IN CSV:" if timestamp in saved_times else "MISSING FROM CSV:"
            )


if __name__ == "__main__":
    main()