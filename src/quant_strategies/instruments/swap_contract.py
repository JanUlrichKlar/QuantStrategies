# -*- coding: utf-8 -*-
# Description: Swap contracts (OTC), abstract placeholders.

from __future__ import annotations
from typing import Optional
from quant_strategies.instruments.derivative_instrument import DerivativeInstrument


class SwapContract(DerivativeInstrument):
    """Base for OTC swaps."""
    def __init__(self, ticker: str, data_provider=None, currency: Optional[str] = "USD", **kwargs):
        super().__init__(ticker, data_provider, currency, **kwargs)
        # Add generic fields for legs, notionals, tenors, etc.


class InterestRateSwap(SwapContract):
    """Plain-vanilla fixed-for-floating IRS."""
    pass


class CreditDefaultSwap(SwapContract):
    """CDS placeholder."""
    pass


class TotalReturnSwap(SwapContract):
    """TRS placeholder."""
    pass
