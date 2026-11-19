
import MetaTrader5 as mt5

if not mt5.initialize():
    print("MT5 initialization failed:", mt5.last_error())
    raise SystemExit

try:
    # Account information
    account = mt5.account_info()

    print("\n========== ACCOUNT INFORMATION ==========")

    if account:
        print("Login:", account.login)
        print("Server:", account.server)
        print("Currency:", account.currency)
        print("Balance:", account.balance)
        print("Equity:", account.equity)
        print("Leverage:", account.leverage)
        print("Trade allowed:", account.trade_allowed)
    else:
        print("Account information unavailable:", mt5.last_error())

    # XAUUSD symbol information
    symbol = "XAUUSD"

    print("\n========== SYMBOL INFORMATION ==========")

    if not mt5.symbol_select(symbol, True):
        print("Symbol selection failed:", mt5.last_error())
    else:
        info = mt5.symbol_info(symbol)

        if info:
            print("Symbol:", info.name)
            print("Description:", info.description)
            print("Contract size:", info.trade_contract_size)
            print("Digits:", info.digits)
            print("Point:", info.point)
            print("Tick size:", info.trade_tick_size)
            print("Tick value:", info.trade_tick_value)
            print("Minimum volume:", info.volume_min)
            print("Maximum volume:", info.volume_max)
            print("Volume step:", info.volume_step)
            print("Stops level:", info.trade_stops_level)
            print("Execution mode:", info.trade_exemode)
            print("Filling mode:", info.filling_mode)

            tick = mt5.symbol_info_tick(symbol)

            if tick:
                print("\n========== LIVE MARKET QUOTE ==========")
                print("Bid:", tick.bid)
                print("Ask:", tick.ask)
                print("Spread:", round(tick.ask - tick.bid, info.digits))
                print("Last update:", tick.time)

        else:
            print("Symbol information unavailable:", mt5.last_error())

finally:
    mt5.shutdown()
