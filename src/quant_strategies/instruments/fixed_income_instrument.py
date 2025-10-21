# -*- coding: utf-8 -*-
# Description: Base for fixed income instruments (bonds, bills, notes).

from __future__ import annotations
from typing import Optional
from datetime import date

from quant_strategies.instruments.financial_instrument import FinancialInstrument


class FixedIncomeInstrument(FinancialInstrument):
    """
    Common fields for bonds and notes. Concrete subclasses should define how to
    obtain price/yield from the provider.
    """
    def __init__(
        self,
        ticker: str,
        data_provider=None,
        currency: str = "USD",
        *,
        issuer: Optional[str] = None,
        coupon: Optional[float] = None,       # as decimal, e.g., 0.03 for 3%
        coupon_freq: Optional[int] = None,    # payments per year
        issue_date: Optional[date] = None,
        maturity: Optional[date] = None,
        day_count: Optional[str] = None,      # e.g., "30/360", "ACT/365"
    ):
        super().__init__(ticker, data_provider, currency)
        self.issuer = issuer
        self.coupon = coupon
        self.coupon_freq = coupon_freq
        self.issue_date = issue_date
        self.maturity = maturity
        self.day_count = day_count

        # Market measures (to be filled by provider or analytics)
        self.ytm: Optional[float] = None
        self.duration: Optional[float] = None
        self.convexity: Optional[float] = None

    def update_live_data(self):
        if self.client is None:
            raise RuntimeError("No data provider attached.")
        # Provider should return either clean price or yield; adapt as needed.
        details = self.client.get_contract_details(self.ticker, self.currency or "USD")
        self.contract = details.contract
        self.longName = getattr(details, "longName", None)
        # TODO: request quotes/ytm/duration if available in your provider
