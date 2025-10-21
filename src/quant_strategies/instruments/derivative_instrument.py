# -*- coding: utf-8 -*-
# Description: Base class for derivatives (options, futures, swaps).

from __future__ import annotations
from typing import Optional
from quant_strategies.instruments.financial_instrument import FinancialInstrument


class DerivativeInstrument(FinancialInstrument):
    """
    Base for derivatives that reference an underlying instrument.
    """
    def __init__(self, ticker: str, data_provider=None, currency: Optional[str] = "USD", *, underlying: Optional[FinancialInstrument] = None):
        super().__init__(ticker, data_provider, currency)
        self.underlying = underlying
        self.multiplier: Optional[float] = None

    def update_live_data(self):
        if self.client is None:
            raise RuntimeError("No data provider attached.")
        # Concrete subclasses must implement details (contract spec, price retrieval).
        raise NotImplementedError("Use concrete derivative types.")
