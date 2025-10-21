
# qs_bootstrap.py
# Minimal utilities to simplify notebooks.
# Comments in English.

from __future__ import annotations

import os
import sys
from pathlib import Path

def _read_settings_file() -> dict:
    """
    Try to read a user settings file from ~/.quantstrategies/qs_settings.json.
    Returns {} if not present.
    """
    try:
        import json
        home = Path(os.environ.get("USERPROFILE") or Path.home())
        cfg_path = home / ".quantstrategies" / "qs_settings.json"
        if cfg_path.exists():
            with open(cfg_path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception:
        pass
    return {}

def setup_paths(qs_path: str | None = None, mdc_path: str | None = None) -> tuple[Path, Path]:
    """
    Add QuantStrategies and MarketDataClient 'src' folders to sys.path.
    Priority order:
      1) explicit args
      2) environment variables QS_PATH / MDC_PATH
      3) ~/.quantstrategies/qs_settings.json
    """
    settings = _read_settings_file()
    qs = Path(qs_path or os.environ.get("QS_PATH") or settings.get("QS_PATH", ""))
    mdc = Path(mdc_path or os.environ.get("MDC_PATH") or settings.get("MDC_PATH", ""))

    # Fallback defaults – adjust once and store in settings to avoid editing notebooks.
    if not qs:
        qs = Path(r"C:\\Users\\jankl\\OneDrive\\pyprojects\\QuantStrategies")
    if not mdc:
        mdc = Path(r"C:\\Users\\jankl\\OneDrive\\pyprojects\\MarketDataClient")

    for base in (qs, mdc):
        src = base / "src"
        if str(src) not in sys.path:
            sys.path.append(str(src))
    return qs, mdc

def start_loop_if_needed():
    """
    Make ib_insync compatible with a running Jupyter event loop.
    Safe to call multiple times.
    """
    try:
        import asyncio
        loop = asyncio.get_event_loop()
        if loop.is_running():
            from ib_insync import util
            util.startLoop()
    except Exception:
        pass

def connect_client(mdc_base: str | Path, market_data_type: int = 3):
    """
    Connect MarketDataClient and set the desired market data type (default: delayed=3).
    Returns (mdc, ibkr_service).
    \"\"\"
    from market_data_client import MarketDataClient
    from pathlib import Path
    mdc = MarketDataClient(base_path=Path(mdc_base))
    mdc.connect()
    # set market data mode after connect
    mdc.ibkr.ib.reqMarketDataType(market_data_type)
    return mdc, mdc.ibkr

def display_df(df, head=10):
    \"\"\"
    Robust display that works with/without IPython.
    \"\"\"
    try:
        from IPython.display import display  # type: ignore
        display(df.head(head) if hasattr(df, "head") else df)
    except Exception:
        print(df.head(head) if hasattr(df, "head") else df)
