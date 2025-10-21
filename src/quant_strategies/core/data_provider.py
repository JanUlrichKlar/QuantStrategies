# src/quant_strategies/core/data_provider.py
from typing import Protocol, Iterable, Any
import pandas as pd

class MarketDataProvider(Protocol):
    """
    Minimal interface that QuantStrategies depends on.
    Any concrete provider (IBKR, CSV, Yahoo, Mock) can implement this.
    """

    # Live & contracts
    def get_contract_details(self, ticker: str, currency: str) -> Any: ...
    def req_tickers(self, contract: Any) -> Iterable[Any]: ...

    # Historical
    def get_historical_data(
        self,
        contract: Any,
        period: str,
        interval: str,
        what_to_show: str = "TRADES",
        use_rth: bool = True,
    ) -> pd.DataFrame: ...

    # Options
    def fetch_options_chain(
        self,
        symbol: str,
        currency: str = "USD",
        exchange: str = "SMART",
    ) -> pd.DataFrame: ...
