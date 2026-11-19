
import MetaTrader5 as mt5
import pandas as pd

SYMBOL = "XAUUSDc"

TIMEFRAMES = {
    "MN1": mt5.TIMEFRAME_MN1,
    "W1": mt5.TIMEFRAME_W1,
    "D1": mt5.TIMEFRAME_D1,
    "H4": mt5.TIMEFRAME_H4,
    "H1": mt5.TIMEFRAME_H1,
    "M15": mt5.TIMEFRAME_M15,
    "M5": mt5.TIMEFRAME_M5,
}

if not mt5.initialize():
    print("Initialization failed:", mt5.last_error())
    raise SystemExit

try:
    if not mt5.symbol_select(SYMBOL, True):
        print("Symbol selection failed:", mt5.last_error())
        raise SystemExit

    print("Historical depth test:", SYMBOL)

    for name, timeframe in TIMEFRAMES.items():
        rates = mt5.copy_rates_from_pos(
            SYMBOL, timeframe, 1, 100000
        )

        print(f"\n========== {name} ==========")

        if rates is None or len(rates) == 0:
            print("No data:", mt5.last_error())
            continue

        df = pd.DataFrame(rates)
        df["time"] = pd.to_datetime(
            df["time"], unit="s", utc=True
        )

        print("Candles returned:", len(df))
        print("Oldest candle:", df["time"].min())
        print("Newest candle:", df["time"].max())

finally:
    mt5.shutdown()
