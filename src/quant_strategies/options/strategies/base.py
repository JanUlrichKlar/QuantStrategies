# -*- coding: utf-8 -*-
# Description: Minimal strategy engine to compose option/underlying legs and compute P&L at expiry.

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Iterable, Tuple
import numpy as np


@dataclass(frozen=True)
class OptionLeg:
    """
    Represents a single listed option leg.

    side: +1 for long, -1 for short
    kind: "C" (call) or "P" (put)
    strike: strike price
    expiry: any opaque object (date string, datetime) kept for reference
    qty: number of option contracts
    price: entry premium per underlying unit (e.g., per share). Positive number.
    multiplier: units per contract (e.g., 100 shares per contract)
    """
    side: int
    kind: str
    strike: float
    expiry: object
    qty: int = 1
    price: float = 0.0
    multiplier: int = 100


@dataclass(frozen=True)
class UnderlyingLeg:
    """
    Represents an underlying (stock) position.

    shares: positive for long, negative for short
    entry_price: price at which the underlying position is valued for P&L.
                 If you model a 'snapshot now', set entry_price = current spot.
    """
    shares: int
    entry_price: float


@dataclass
class StrategyBase:
    """
    A composed options+underlying strategy with deterministic payoff at expiry.
    Provides payoff grid, breakeven(s), and max profit/loss via scanning.
    """
    underlying: Optional[UnderlyingLeg] = None
    option_legs: List[OptionLeg] = field(default_factory=list)
    name: str = "CustomStrategy"

    # ---------- Cashflow helpers ----------

    def _entry_cashflow(self) -> float:
        """
        Entry cash flow (t=0). For options, paying a premium (long) is negative CF;
        receiving a premium (short) is positive CF.
        For underlying we model at entry_price; if your position pre-exists, set entry_price accordingly.
        """
        cf = 0.0
        # Options
        for leg in self.option_legs:
            # long (side=+1) -> pay premium -> negative CF
            # short (side=-1) -> receive premium -> positive CF
            cf += -leg.side * leg.price * leg.qty * leg.multiplier
        # Underlying
        if self.underlying:
            # long shares -> buy -> negative CF; short -> positive CF
            cf += -float(self.underlying.shares) * float(self.underlying.entry_price)
        return float(cf)

    # ---------- Payoff at expiry ----------

    @staticmethod
    def _option_payoff(kind: str, strike: float, ST: float) -> float:
        """Plain option intrinsic value at expiry for one underlying unit."""
        if kind.upper() == "C":
            return max(ST - strike, 0.0)
        elif kind.upper() == "P":
            return max(strike - ST, 0.0)
        raise ValueError("kind must be 'C' or 'P'.")

    def payoff_at_expiry(self, ST: float) -> float:
        """
        Profit/loss at expiry price ST including entry cash flows.
        """
        pnl = 0.0
        # Options intrinsic values
        for leg in self.option_legs:
            intrinsic = self._option_payoff(leg.kind, leg.strike, ST)
            pnl += leg.side * intrinsic * leg.qty * leg.multiplier
        # Underlying terminal value minus entry cash outlay
        if self.underlying:
            pnl += float(self.underlying.shares) * float(ST)
        # Add entry CF (premiums and underlying initial outlay)
        pnl += self._entry_cashflow()
        return float(pnl)

    # ---------- Analytics via grid scan ----------

    def payoff_profile(
        self, st_min: float, st_max: float, n: int = 400
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Vectorized payoff over a price range.
        Returns (ST_grid, PnL_grid)
        """
        ST = np.linspace(st_min, st_max, n)
        pnl = np.array([self.payoff_at_expiry(s) for s in ST], dtype=float)
        return ST, pnl

    def breakevens(self, st_min: float, st_max: float, n: int = 400, tol: float = 1e-6) -> List[float]:
        """
        Approximate breakeven points as zero-crossings on the payoff grid.
        """
        ST, pnl = self.payoff_profile(st_min, st_max, n)
        zeros: List[float] = []
        for i in range(1, len(pnl)):
            if pnl[i - 1] == 0:
                zeros.append(float(ST[i - 1]))
            elif pnl[i - 1] * pnl[i] < 0:
                # Linear interpolation between two grid points
                x0, x1 = ST[i - 1], ST[i]
                y0, y1 = pnl[i - 1], pnl[i]
                xz = x0 - y0 * (x1 - x0) / (y1 - y0)
                zeros.append(float(xz))
        # Deduplicate numerically
        zeros = sorted({round(z, 6) for z in zeros})
        return zeros

    def max_profit_loss(self, st_min: float, st_max: float, n: int = 400) -> Tuple[float, float]:
        """
        Estimate (max_profit, max_loss) on the given grid. Values may be unbounded.
        """
        ST, pnl = self.payoff_profile(st_min, st_max, n)
        return float(np.max(pnl)), float(np.min(pnl))
