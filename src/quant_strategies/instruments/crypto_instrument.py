# -*- coding: utf-8 -*-
# Description: Crypto instruments.

from __future__ import annotations
from quant_strategies.instruments.financial_instrument import FinancialInstrument


class CryptoAsset(FinancialInstrument):
    """Spot crypto (e.g., BTC, ETH)."""
    def __init__(self, ticker: str, data_provider=None):
        super().__init__(ticker, data_provider, currency=None)

    def update_live_data(self):
        if self.client is None:
            raise RuntimeError("No data provider attached.")
        details = self.client.get_contract_details(self.ticker, "USD")
        self.contract = details.contract
        self.longName = getattr(details, "longName", None)
        t = self.client.req_tickers(self.contract)[0]
        self.price = float(getattr(t, "marketPrice", lambda: None)() or getattr(t, "close", None))
