
import MetaTrader5 as mt5

if not mt5.initialize():
    print("INITIALIZATION FAILED:", mt5.last_error())
    raise SystemExit

try:
    print("TERMINAL:", mt5.terminal_info())
    print("ACCOUNT:", mt5.account_info())

    symbol = "XAUUSD"

    selected = mt5.symbol_select(symbol, True)
    print("\nSYMBOL SELECTED:", selected)
    print("SYMBOL INFO:", mt5.symbol_info(symbol))
    print("LATEST TICK:", mt5.symbol_info_tick(symbol))

    for name, timeframe in [
        ("M5", mt5.TIMEFRAME_M5),
        ("D1", mt5.TIMEFRAME_D1),
    ]:
        print(f"\nTESTING {name}")

        rates = mt5.copy_rates_from_pos(
            symbol, timeframe, 0, 10
        )

        print("RESULT:", rates)
        print("ERROR:", mt5.last_error())

finally:
    mt5.shutdown()
