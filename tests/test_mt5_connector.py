
from src.xauusd.data.mt5_connector import MT5Connector


def main():
    connector = MT5Connector(symbol="XAUUSDc")

    with connector.session() as connection:

        account = connection.get_account_info()
        symbol = connection.get_symbol_info()
        tick = connection.get_latest_tick()

        print("\n========== ACCOUNT ==========")
        print("Currency:", account.currency)
        print("Balance:", account.balance)
        print("Equity:", account.equity)
        print("Leverage:", account.leverage)

        print("\n========== CONTRACT SPECIFICATIONS ==========")
        print("Symbol:", symbol.name)
        print("Contract size:", symbol.trade_contract_size)
        print("Digits:", symbol.digits)
        print("Point:", symbol.point)
        print("Tick size:", symbol.trade_tick_size)
        print("Tick value:", symbol.trade_tick_value)
        print("Tick value profit:", symbol.trade_tick_value_profit)
        print("Tick value loss:", symbol.trade_tick_value_loss)

        print("\n========== VOLUME RULES ==========")
        print("Minimum volume:", symbol.volume_min)
        print("Maximum volume:", symbol.volume_max)
        print("Volume step:", symbol.volume_step)
        print("Volume limit:", symbol.volume_limit)

        print("\n========== EXECUTION RULES ==========")
        print("Stops level:", symbol.trade_stops_level)
        print("Freeze level:", symbol.trade_freeze_level)
        print("Filling mode:", symbol.filling_mode)
        print("Execution mode:", symbol.trade_exemode)

        print("\n========== MARKET QUOTE ==========")
        print("Bid:", tick.bid)
        print("Ask:", tick.ask)
        print("Spread:", round(tick.ask - tick.bid, symbol.digits))


if __name__ == "__main__":
    main()
