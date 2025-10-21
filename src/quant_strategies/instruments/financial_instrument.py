# -*- coding: utf-8 -*-
# Description: Base class for all financial instruments.

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from quant_strategies.core.data_provider import MarketDataProvider


class FinancialInstrument(ABC):
    """
    Abstract base for all instruments. The base does not enforce a permanent
    provider connection; subclasses may attach a provider or work in snapshot mode.
    """

    def __init__(self, ticker: str, data_provider: Optional["MarketDataProvider"], currency: str = "USD"):
        if not ticker or not isinstance(ticker, str):
            raise ValueError("A valid ticker (string) is required.")

        self.ticker = ticker
        self.client: Optional["MarketDataProvider"] = data_provider
        self.price: Optional[float] = None
        self.currency: Optional[str] = currency
        self.longName: Optional[str] = None
        self.contract = None

    def __repr__(self):
        price_str = f"{self.price:,.2f}" if self.price is not None else "N/A"
        currency_symbol = "€" if self.currency == "EUR" else "$"
        name_str = self.longName if self.longName else self.ticker
        return f"{self.__class__.__name__}(name='{name_str}', price={currency_symbol}{price_str})"

    @abstractmethod
    def update_live_data(self):
        """Update live fields for this instrument using the attached provider."""
        raise NotImplementedError
