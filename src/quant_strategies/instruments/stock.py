# -*- coding: utf-8 -*-
# Description: Stock instrument + convenience builders for long-underlying strategies.

from __future__ import annotations

from typing import Optional
from quant_strategies.core.data_provider import MarketDataProvider
from quant_strategies.instruments.equity_instrument import EquityInstrument

# Strategy pieces
from quant_strategies.options.strategies.base import (
    StrategyBase, UnderlyingLeg, OptionLeg
)


class Stock(EquityInstrument):
    """Represents a common stock."""

    def __init__(
        self,
        ticker: str,
        data_provider: Optional[MarketDataProvider] = None,
        currency: str = "USD",
        options_exchange: str = "SMART",
        **auto_kwargs,
    ):
        super().__init__(ticker, data_provider, currency, options_exchange, **auto_kwargs)
        self.sector: Optional[str] = None
        self.industry: Optional[str] = None
        self.pe_ratio: Optional[float] = None

    # ----------------------- Strategy Builders (long underlying) -----------------------

    def covered_call(
        self,
        *,
        strike: float,
        expiry,
        call_price: float,
        contracts: int = 1,
        multiplier: int = 100,
        shares: Optional[int] = None,
        stock_entry: Optional[float] = None,
        name: str = "Covered Call",
    ) -> StrategyBase:
        """
        Long stock + short call.
        If shares is None, default to contracts*multiplier to be fully covered.
        stock_entry defaults to current price (self.price) if not provided.
        """
        if shares is None:
            shares = contracts * multiplier
        if stock_entry is None:
            if self.price is None:
                raise ValueError("Stock price not loaded; provide stock_entry or call update().")
            stock_entry = float(self.price)

        underlying = UnderlyingLeg(shares=shares, entry_price=float(stock_entry))
        short_call = OptionLeg(side=-1, kind="C", strike=float(strike), expiry=expiry,
                               qty=contracts, price=float(call_price), multiplier=multiplier)
        return StrategyBase(underlying=underlying, option_legs=[short_call], name=name)

    def protective_put(
        self,
        *,
        strike: float,
        expiry,
        put_price: float,
        contracts: int = 1,
        multiplier: int = 100,
        shares: Optional[int] = None,
        stock_entry: Optional[float] = None,
        name: str = "Protective Put",
    ) -> StrategyBase:
        """
        Long stock + long put.
        """
        if shares is None:
            shares = contracts * multiplier
        if stock_entry is None:
            if self.price is None:
                raise ValueError("Stock price not loaded; provide stock_entry or call update().")
            stock_entry = float(self.price)

        underlying = UnderlyingLeg(shares=shares, entry_price=float(stock_entry))
        long_put = OptionLeg(side=+1, kind="P", strike=float(strike), expiry=expiry,
                             qty=contracts, price=float(put_price), multiplier=multiplier)
        return StrategyBase(underlying=underlying, option_legs=[long_put], name=name)

    def collar(
        self,
        *,
        put_strike: float,
        call_strike: float,
        expiry,
        put_price: float,
        call_price: float,
        contracts: int = 1,
        multiplier: int = 100,
        shares: Optional[int] = None,
        stock_entry: Optional[float] = None,
        name: str = "Collar",
    ) -> StrategyBase:
        """
        Long stock + long put + short call (usually same expiry; zero-cost possible).
        """
        if shares is None:
            shares = contracts * multiplier
        if stock_entry is None:
            if self.price is None:
                raise ValueError("Stock price not loaded; provide stock_entry or call update().")
            stock_entry = float(self.price)

        underlying = UnderlyingLeg(shares=shares, entry_price=float(stock_entry))
        long_put = OptionLeg(side=+1, kind="P", strike=float(put_strike), expiry=expiry,
                             qty=contracts, price=float(put_price), multiplier=multiplier)
        short_call = OptionLeg(side=-1, kind="C", strike=float(call_strike), expiry=expiry,
                               qty=contracts, price=float(call_price), multiplier=multiplier)
        return StrategyBase(underlying=underlying, option_legs=[long_put, short_call], name=name)

    def covered_straddle(
        self,
        *,
        strike: float,
        expiry,
        call_price: float,
        put_price: float,
        contracts: int = 1,
        multiplier: int = 100,
        shares: Optional[int] = None,
        stock_entry: Optional[float] = None,
        name: str = "Covered Straddle",
    ) -> StrategyBase:
        """
        Long stock + short call + short put at same strike/expiry.
        Warning: Large downside risk beyond the put strike.
        """
        if shares is None:
            shares = contracts * multiplier
        if stock_entry is None:
            if self.price is None:
                raise ValueError("Stock price not loaded; provide stock_entry or call update().")
            stock_entry = float(self.price)

        underlying = UnderlyingLeg(shares=shares, entry_price=float(stock_entry))
        short_call = OptionLeg(side=-1, kind="C", strike=float(strike), expiry=expiry,
                               qty=contracts, price=float(call_price), multiplier=multiplier)
        short_put = OptionLeg(side=-1, kind="P", strike=float(strike), expiry=expiry,
                              qty=contracts, price=float(put_price), multiplier=multiplier)
        return StrategyBase(underlying=underlying, option_legs=[short_call, short_put], name=name)

    def covered_strangle(
        self,
        *,
        put_strike: float,
        call_strike: float,
        expiry,
        call_price: float,
        put_price: float,
        contracts: int = 1,
        multiplier: int = 100,
        shares: Optional[int] = None,
        stock_entry: Optional[float] = None,
        name: str = "Covered Strangle",
    ) -> StrategyBase:
        """
        Long stock + short OTM put + short OTM call (different strikes).
        """
        if shares is None:
            shares = contracts * multiplier
        if stock_entry is None:
            if self.price is None:
                raise ValueError("Stock price not loaded; provide stock_entry or call update().")
            stock_entry = float(self.price)

        underlying = UnderlyingLeg(shares=shares, entry_price=float(stock_entry))
        short_call = OptionLeg(side=-1, kind="C", strike=float(call_strike), expiry=expiry,
                               qty=contracts, price=float(call_price), multiplier=multiplier)
        short_put = OptionLeg(side=-1, kind="P", strike=float(put_strike), expiry=expiry,
                              qty=contracts, price=float(put_price), multiplier=multiplier)
        return StrategyBase(underlying=underlying, option_legs=[short_put, short_call], name=name)
