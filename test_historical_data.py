
import MetaTrader5 as mt5
import pandas as pd

SYMBOL = "XAUUSDc"

TIMEFRAMES = {
    "D1": mt5.TIMEFRAME_D1,
    "H4": mt5.TIMEFRAME_H4,
    "H1": mt5.TIMEFRAME_H1,
    "M15": mt5.TIMEFRAME_M15,
    "M5": mt5.TIMEFRAME_M5,
}

if not mt5.initialize():
    print("MT5 initialization failed:", mt5.last_error())
    raise SystemExit

try:
    print(f"\nHistorical data test: {SYMBOL}")

    for name, timeframe in TIMEFRAMES.items():

        # Start at position 1 to exclude the currently forming candle.
        rates = mt5.copy_rates_from_pos(
            SYMBOL,
            timeframe,
            1,
            10
        )

        print(f"\n========== {name} ==========")

        if rates is None or len(rates) == 0:
            print("No historical data returned.")
            print("MT5 error:", mt5.last_error())
            continue

        df = pd.DataFrame(rates)

        # Convert MT5 timestamps from Unix seconds to UTC.
        df["time"] = pd.to_datetime(
            df["time"],
            unit="s",
            utc=True
        )

        print("Candles retrieved:", len(df))
        print("Latest closed candle:", df["time"].iloc[-1])

        print(
            df[
                ["time", "open", "high", "low", "close", "tick_volume"]
            ].tail(5).to_string(index=False)
        )

finally:
    mt5.shutdown()
