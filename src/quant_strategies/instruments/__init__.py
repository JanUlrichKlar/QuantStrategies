# -*- coding: utf-8 -*-
# Re-export commonly used instruments for convenient imports.

from .financial_instrument import FinancialInstrument
from .equity_instrument import EquityInstrument
from .stock import Stock
from .etf import ETF
from .fixed_income_instrument import FixedIncomeInstrument
from .bond import GovernmentBond, CorporateBond, MunicipalBond
from .fx_instrument import FXPair
from .commodity_instrument import SpotCommodity
from .crypto_instrument import CryptoAsset
from .index_instrument import IndexInstrument
from .derivative_instrument import DerivativeInstrument
from .option_contract import OptionContract, EquityOption, IndexOption
from .future_contract import (
    FutureContract,
    EquityIndexFuture,
    CommodityFuture,
    RateFuture,
    FXFuture,
    SingleStockFuture,
)
from .swap_contract import SwapContract, InterestRateSwap, CreditDefaultSwap, TotalReturnSwap
