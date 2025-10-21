# -*- coding: utf-8 -*-
# Description: Futures contract (equity index, commodity, rate, FX).

from __future__ import annotations
from typing import Optional

from quant_strategies.instruments.derivative_instrument import DerivativeInstrument


class FutureContract(DerivativeInstrument):
    """
    Generic futures contract. Concrete contracts specialize symbol root/exchange.
    """
    def __init__(
        self,
        ticker: str,
        data_provider=None,
        currency: Optional[str] = "USD",
        *,
        symbol_root: Optional[str] = None,
        expiry: Optional[str] = None,     # e.g., "202512"
        exchange: Optional[str] = None,
        multiplier: Optional[float] = None,
        tick_size: Optional[float] = None,
        settlement: Optional[str] = None, # "cash" or "physical"
        underlying=None,
    ):
        super().__init__(ticker, data_provider, currency, underlying=underlying)
        self.symbol_root = symbol_root
        self.expiry = expiry
        self.exchange = exchange
        self.multiplier = multiplier
        self.tick_size = tick_size
        self.settlement = settlement

    def update_live_data(self):
        if self.client is None:
            raise RuntimeError("No data provider attached.")
        # TODO: qualify futures contract and request last/market price
        pass


class EquityIndexFuture(FutureContract):
    """Equity index future (e.g., ES, FDAX)."""
    pass


class CommodityFuture(FutureContract):
    """Commodity future (e.g., CL, GC)."""
    pass


class RateFuture(FutureContract):
    """Interest rate future."""
    pass


class FXFuture(FutureContract):
    """FX future."""
    pass


class SingleStockFuture(FutureContract):
    """Single-stock future."""
    pass
