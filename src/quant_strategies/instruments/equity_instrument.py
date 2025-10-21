# -*- coding: utf-8 -*-
# Description: Common functionality for equities/ETFs, with optional auto-connect snapshot on init.

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Optional

import pandas as pd

from quant_strategies.instruments.financial_instrument import FinancialInstrument
from quant_strategies.core.data_provider import MarketDataProvider


class EquityInstrument(FinancialInstrument):
    """
    Equity-like instrument that supports two modes:
    - Connected mode: a provider is attached and used.
    - Snapshot mode: if no provider is given, the constructor will temporarily connect
      to the default IBKR provider, fetch data, then disconnect and detach the provider.
    """

    def __init__(
        self,
        ticker: str,
        data_provider: Optional[MarketDataProvider],
        currency: str = "USD",
        options_exchange: str = "SMART",
        *,
        # Auto-connect behavior when data_provider is None:
        preload_history: bool = True,
        history_period: str = "6 M",
        history_interval: str = "1 day",
        market_data_type: int = 3,  # 3 = delayed, robust in dev
        base_path: Optional[str] = None,  # MarketDataClient base path (can be auto-resolved)
    ):
        super().__init__(ticker, data_provider, currency)

        self.exchange: Optional[str] = None
        self.options_exchange = options_exchange
        self.historical_prices: Optional[pd.DataFrame] = None
        self.historical_volatility: Optional[float] = None

        if self.client is not None:
            # Connected mode: populate immediately.
            self.update_live_data()
            if preload_history:
                self._load_history_via_attached_client(history_period, history_interval)
        else:
            # Snapshot mode: temporarily connect, fetch, disconnect, keep data only.
            self._init_via_temp_connection(
                market_data_type=market_data_type,
                preload_history=preload_history,
                history_period=history_period,
                history_interval=history_interval,
                base_path=base_path,
            )

    # --------------------------- Live & History helpers ---------------------------

    def update_live_data(self):
        """Fetch contract + a fresh price; prefer market over close."""
        if self.client is None:
            raise RuntimeError(
                "No data provider attached. Use update(..., base_path=...) to refresh via a temporary connection."
            )

        details = self.client.get_contract_details(self.ticker, self.currency or "USD")
        self.contract = details.contract
        self.longName = getattr(details, "longName", None)
        self.exchange = getattr(self.contract, "primaryExchange", None)
        self.currency = getattr(self.contract, "currency", self.currency)

        tickers = self.client.req_tickers(self.contract)
        if not tickers:
            raise ValueError(f"No ticker data for {self.ticker} received.")

        t0 = next(iter(tickers))
        market_price = getattr(t0, "marketPrice", lambda: None)()
        close_price = getattr(t0, "close", None)

        if pd.notna(market_price) and market_price and market_price > 0:
            self.price = float(market_price)
        elif pd.notna(close_price) and close_price and close_price > 0:
            self.price = float(close_price)
        else:
            raise ValueError(f"Could not obtain a valid price for {self.ticker}.")

    def _load_history_via_attached_client(self, period: str, interval: str):
        """Load historical data using the already attached provider/contract."""
        if self.client is None or self.contract is None:
            raise RuntimeError("Cannot load history without an attached provider and qualified contract.")
        self.historical_prices = self.client.get_historical_data(
            contract=self.contract,
            period=period,
            interval=interval,
        )

    # --------------------------- Snapshot init (auto-connect) ----------------------

    def _init_via_temp_connection(
        self,
        *,
        market_data_type: int,
        preload_history: bool,
        history_period: str,
        history_interval: str,
        base_path: Optional[str],
    ):
        """
        Temporarily connect to the default IBKR provider (MarketDataClient),
        populate fields, then disconnect and leave the object provider-less.
        """
        resolved = self._resolve_mdc_base(base_path)
        from market_data_client import MarketDataClient  # import here to avoid hard import-time coupling

        mdc = MarketDataClient(base_path=resolved)
        # Jupyter loop guard is handled inside your IBKRService.connect already; otherwise add util.startLoop() here.
        mdc.connect()
        try:
            mdc.ibkr.ib.reqMarketDataType(market_data_type)
            # Attach temporarily and populate
            self.client = mdc.ibkr
            self.update_live_data()
            if preload_history:
                self._load_history_via_attached_client(history_period, history_interval)
        finally:
            # Clean up and detach -> snapshot
            mdc.disconnect()
            self.client = None

    @staticmethod
    def _resolve_mdc_base(base_path: Optional[str]) -> Path:
        """
        Resolve the MarketDataClient base path in this order:
        1) explicit base_path argument
        2) environment variable MDC_PATH
        3) ~/.quantstrategies/qs_settings.json -> { "MDC_PATH": "..." }
        4) sensible fallback (can be adjusted)
        """
        if base_path:
            return Path(base_path)

        env = os.environ.get("MDC_PATH")
        if env:
            return Path(env)

        try:
            home = Path(os.environ.get("USERPROFILE") or Path.home())
            cfg = home / ".quantstrategies" / "qs_settings.json"
            if cfg.exists():
                with open(cfg, "r", encoding="utf-8") as f:
                    js = json.load(f)
                    mdc_path = js.get("MDC_PATH")
                    if mdc_path:
                        return Path(mdc_path)
        except Exception as e:
            logging.debug("Settings read failed: %s", e)

        # Final fallback: adjust to your default once and/or add to settings file.
        return Path(r"C:\Users\jankl\OneDrive\pyprojects\MarketDataClient")

    # ------------------------------- On-demand update -----------------------------

    def update(
        self,
        *,
        provider: Optional[MarketDataProvider] = None,
        base_path: Optional[str] = None,
        market_data_type: int = 3,
        reload_history: bool = False,
        history_period: str = "6 M",
        history_interval: str = "1 day",
    ):
        """
        Refresh data on demand.
        - If 'provider' is given: use it (no connect/disconnect here).
        - Else if 'base_path' is given: temporarily connect, refresh, and detach.
        - Else if self.client exists: use the attached one.
        - Else: temporarily connect using auto-resolved base path.
        """
        if provider is not None:
            self.client = provider
            self.update_live_data()
            if reload_history:
                self._load_history_via_attached_client(history_period, history_interval)
            return

        # Temporary connection path
        resolved = self._resolve_mdc_base(base_path)
        from market_data_client import MarketDataClient

        mdc = MarketDataClient(base_path=resolved)
        mdc.connect()
        try:
            mdc.ibkr.ib.reqMarketDataType(market_data_type)
            self.client = mdc.ibkr
            self.update_live_data()
            if reload_history:
                self._load_history_via_attached_client(history_period, history_interval)
        finally:
            mdc.disconnect()
            self.client = None

    # ------------------------------- Options --------------------------------------

    def fetch_options_chain(self) -> pd.DataFrame:
        """
        Fetch a compact options chain for this equity using the configured options_exchange.
        Snapshot-mode users can call update(..., base_path=...) first to attach temporarily,
        then call this within the same cell/script, or call a convenience wrapper externally.
        """
        if self.client is None:
            raise RuntimeError("No provider attached. Call update(..., base_path=...) first or pass a provider.")
        return self.client.fetch_options_chain(self.ticker, self.currency or "USD", self.options_exchange)
