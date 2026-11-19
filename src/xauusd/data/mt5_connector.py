
"""
MT5 Connector
-------------
Establishes a read-only research connection to MetaTrader 5.

Responsibilities:
- Initialize and shut down MT5.
- Verify terminal and account connectivity.
- Identify the configured trading symbol.
- Retrieve symbol specifications and live quotes.

No order execution functionality is included.
"""

import logging
from contextlib import contextmanager
from typing import Iterator

import MetaTrader5 as mt5


logger = logging.getLogger(__name__)


class MT5ConnectionError(Exception):
    """Raised when an MT5 connection cannot be established."""


class MT5Connector:
    """Read-only connection manager for MetaTrader 5."""

    def __init__(self, symbol: str = "XAUUSDc"):
        self.symbol = symbol
        self.connected = False

    def connect(self) -> None:
        """Initialize MT5 and validate the terminal connection."""

        if self.connected:
            return

        if not mt5.initialize():
            error = mt5.last_error()
            raise MT5ConnectionError(
                f"MT5 initialization failed: {error}"
            )

        terminal = mt5.terminal_info()

        if terminal is None or not terminal.connected:
            mt5.shutdown()
            raise MT5ConnectionError(
                "MT5 terminal is not connected to the broker."
            )

        self.connected = True

        logger.info(
            "Connected to %s | Terminal build: %s",
            terminal.company,
            terminal.build,
        )

        self.select_symbol()

    def disconnect(self) -> None:
        """Close the MT5 connection."""

        if self.connected:
            mt5.shutdown()
            self.connected = False
            logger.info("MT5 connection closed.")

    def select_symbol(self) -> None:
        """Select and validate the configured instrument."""

        if not self.connected:
            raise MT5ConnectionError("MT5 is not connected.")

        if not mt5.symbol_select(self.symbol, True):
            raise MT5ConnectionError(
                f"Could not select {self.symbol}: {mt5.last_error()}"
            )

        info = mt5.symbol_info(self.symbol)

        if info is None:
            raise MT5ConnectionError(
                f"Symbol information unavailable: {self.symbol}"
            )

        logger.info(
            "Selected %s | Contract size: %s | Minimum volume: %s",
            info.name,
            info.trade_contract_size,
            info.volume_min,
        )

    def get_account_info(self):
        """Return current account information."""

        self._require_connection()

        account = mt5.account_info()

        if account is None:
            raise MT5ConnectionError(
                f"Account information unavailable: {mt5.last_error()}"
            )

        return account

    def get_symbol_info(self):
        """Return broker specifications for the configured symbol."""

        self._require_connection()

        info = mt5.symbol_info(self.symbol)

        if info is None:
            raise MT5ConnectionError(
                f"Symbol information unavailable: {mt5.last_error()}"
            )

        return info

    def get_latest_tick(self):
        """Return the latest available bid/ask quote."""

        self._require_connection()

        tick = mt5.symbol_info_tick(self.symbol)

        if tick is None:
            raise MT5ConnectionError(
                f"Tick retrieval failed: {mt5.last_error()}"
            )

        return tick

    def _require_connection(self) -> None:
        """Ensure the connector is initialized."""

        if not self.connected:
            raise MT5ConnectionError("MT5 is not connected.")

    @contextmanager
    def session(self) -> Iterator["MT5Connector"]:
        """Manage connection lifecycle using a context manager."""

        self.connect()

        try:
            yield self
        finally:
            self.disconnect()
