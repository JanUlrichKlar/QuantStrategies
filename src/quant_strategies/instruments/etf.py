# -*- coding: utf-8 -*-
# Description: ETF instrument built atop EquityInstrument.

from __future__ import annotations
from typing import Optional, Protocol, Dict, Any
import pandas as pd

from quant_strategies.instruments.equity_instrument import EquityInstrument
from quant_strategies.core.data_provider import MarketDataProvider


class FundDataProvider(Protocol):
    """Optional metadata provider for ETFs (profile, holdings, NAV, dividends)."""
    def get_etf_profile(self, ticker: str) -> Dict[str, Any]: ...
    def get_holdings(self, ticker: str) -> pd.DataFrame: ...
    def get_dividends(self, ticker: str) -> pd.DataFrame: ...
    def get_nav_history(self, ticker: str) -> pd.DataFrame: ...


class ETF(EquityInstrument):
    """Exchange Traded Fund with optional fund metadata."""
    def __init__(
        self,
        ticker: str,
        data_provider: Optional[MarketDataProvider] = None,
        currency: str = "USD",
        options_exchange: str = "SMART",
        *,
        fund_provider: Optional[FundDataProvider] = None,
        **auto_kwargs,
    ):
        super().__init__(ticker, data_provider, currency, options_exchange, **auto_kwargs)
        self.fund_provider = fund_provider
        self.benchmark: Optional[str] = None
        self.ter: Optional[float] = None
        self.nav_history: Optional[pd.DataFrame] = None
        self.holdings: Optional[pd.DataFrame] = None
        self.dividends: Optional[pd.DataFrame] = None

    # Stubs to be filled if a fund provider is supplied
    def load_fund_profile(self):
        if self.fund_provider:
            p = self.fund_provider.get_etf_profile(self.ticker) or {}
            self.benchmark = p.get("benchmark")
            ter = p.get("ter")
            self.ter = float(ter) if ter is not None else None

    def load_holdings(self):
        if self.fund_provider:
            self.holdings = self.fund_provider.get_holdings(self.ticker)

    def load_dividends(self):
        if self.fund_provider:
            self.dividends = self.fund_provider.get_dividends(self.ticker)

    def load_nav_history(self):
        if self.fund_provider:
            self.nav_history = self.fund_provider.get_nav_history(self.ticker)
