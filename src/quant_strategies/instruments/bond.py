# -*- coding: utf-8 -*-
# Description: Concrete bond instruments.

from __future__ import annotations
from typing import Optional
from quant_strategies.instruments.fixed_income_instrument import FixedIncomeInstrument


class GovernmentBond(FixedIncomeInstrument):
    """Sovereign/government debt security (e.g., UST, Bund)."""
    pass


class CorporateBond(FixedIncomeInstrument):
    """Corporate bond."""
    def __init__(self, ticker: str, data_provider=None, currency: str = "USD", *, rating: Optional[str] = None, **kwargs):
        super().__init__(ticker, data_provider, currency, **kwargs)
        self.rating = rating


class MunicipalBond(FixedIncomeInstrument):
    """Municipal bond."""
    pass
