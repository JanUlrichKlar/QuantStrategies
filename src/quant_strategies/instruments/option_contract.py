# -*- coding: utf-8 -*-
# Description: Listed/OTC option contract.

from __future__ import annotations
from datetime import date
from typing import Optional

from quant_strategies.instruments.derivative_instrument import DerivativeInstrument


class OptionContract(DerivativeInstrument):
    """Generic option contract."""
    def __init__(
        self,
        ticker: str,
        data_provider=None,
        currency: Optional[str] = "USD",
        *,
        right: str,                 # "C" or "P"
        strike: float,
        expiry: date,
        trading_class: Optional[str] = None,
        multiplier: Optional[float] = 100.0,
        underlying=None,
    ):
        super().__init__(ticker, data_provider, currency, underlying=underlying)
        self.right = right
        self.strike = float(strike)
        self.expiry = expiry
        self.trading_class = trading_class
        self.multiplier = multiplier
        # Greeks/IV placeholders
        self.bid: Optional[float] = None
        self.ask: Optional[float] = None
        self.mid: Optional[float] = None
        self.iv: Optional[float] = None
        self.delta: Optional[float] = None
        self.gamma: Optional[float] = None
        self.theta: Optional[float] = None
        self.vega: Optional[float] = None

    def update_live_data(self):
        if self.client is None:
            raise RuntimeError("No data provider attached.")
        # TODO: qualify option contract (via tradingClass/localSymbol or via chain matching)
        # TODO: request market data and Greeks if supported
        pass


class EquityOption(OptionContract):
    """Equity-listed option."""
    pass


class IndexOption(OptionContract):
    """Index option."""
    pass
