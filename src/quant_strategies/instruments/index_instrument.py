# -*- coding: utf-8 -*-
# Description: Non-tradable index, useful as underlying/benchmark.

from __future__ import annotations
from typing import Optional
import pandas as pd

from quant_strategies.instruments.financial_instrument import FinancialInstrument


class IndexInstrument(FinancialInstrument):
    """
    Represents an index (price or total return). Usually non-tradable, but can have
    historical time series and be used for options/futures underlyings.
    """
    def __init__(self, ticker: str, data_provider=None, *, kind: str = "price"):
        super().__init__(ticker, data_provider, currency=None)
        self.kind = kind  # "price" or "total_return"
        self.historical_index: Optional[pd.DataFrame] = None

    def update_live_data(self):
        # Many providers won't have a 'price' for index; leave empty or set last index value.
        if self.client is None:
            raise RuntimeError("No data provider attached.")
        # Optional: fill self.price with latest index level if provider supports it.
        pass
