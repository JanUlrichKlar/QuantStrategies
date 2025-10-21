# -*- coding: utf-8 -*-
# Description: FX instruments.

from __future__ import annotations
from quant_strategies.instruments.financial_instrument import FinancialInstrument


class FXPair(FinancialInstrument):
    """
    Foreign exchange pair (e.g., EURUSD). Ticker is commonly the 6-char code.
    """
    def __init__(self, ticker: str, data_provider=None):
        # FX pairs usually don't need currency set (price is quote currency).
        super().__init__(ticker, data_provider, currency=None)

    def update_live_data(self):
        if self.client is None:
            raise RuntimeError("No data provider attached.")
        details = self.client.get_contract_details(self.ticker, "USD")
        self.contract = details.contract
        self.longName = getattr(details, "longName", None)
        tickers = self.client.req_tickers(self.contract)
        if not tickers:
            raise ValueError(f"No tick for {self.ticker}")
        t0 = next(iter(tickers))
        self.price = float(getattr(t0, "marketPrice", lambda: None)() or getattr(t0, "close", None))
