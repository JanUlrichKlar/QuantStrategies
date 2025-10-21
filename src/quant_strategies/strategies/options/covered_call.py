# File: src/quant_strategies/strategies/options/covered_call.py (Korrigierte Version)
# Description: Implements the Covered Call options strategy.

import logging


class CoveredCall:
    """
    Encapsulates the logic for a Covered Call strategy.

    A covered call involves holding a long position in an asset and writing (selling)
    a call option on that same asset.
    """

    def __init__(self, stock_purchase_price: float, call_strike_price: float, call_premium: float):
        """
        Initializes the Covered Call strategy with its core components.

        Args:
            stock_purchase_price (S₀): The price at which the underlying stock was purchased.
            call_strike_price (X): The strike price of the written call option.
            call_premium (c₀): The premium received for selling the call option.
        """
        if not all(isinstance(arg, (int, float)) and arg >= 0 for arg in
                   [stock_purchase_price, call_strike_price, call_premium]):
            raise ValueError("All price and premium inputs must be positive numbers.")

        self.s0 = stock_purchase_price
        self.x = call_strike_price
        self.c0 = call_premium

        logging.info(f"Covered Call initialized: Stock Price=${self.s0}, Strike=${self.x}, Premium=${self.c0}")

        # Calculate key metrics based on CFA formulas
        self.max_gain = self._calculate_max_gain()
        self.max_loss = self._calculate_max_loss()
        self.breakeven_price = self._calculate_breakeven_price()

    def _calculate_max_gain(self) -> float:
        """Calculates the maximum possible profit per share."""
        # Formula: (Strike Price - Stock Price) + Premium
        return (self.x - self.s0) + self.c0

    def _calculate_max_loss(self) -> float:
        """Calculates the maximum possible loss per share."""
        # Formula: Stock Price - Premium
        return self.s0 - self.c0

    def _calculate_breakeven_price(self) -> float:
        """Calculates the stock price at which the position breaks even."""
        # Formula: Stock Price - Premium
        return self.s0 - self.c0

    def calculate_profit_at_expiration(self, stock_price_at_expiration: float) -> float:
        """
        Calculates the profit/loss per share for a given stock price at expiration.

        Args:
            stock_price_at_expiration (Sₜ): The price of the underlying at expiration.

        Returns:
            The profit or loss per share.
        """
        st = stock_price_at_expiration
        call_payoff = max(0, st - self.x)
        profit = st - call_payoff - self.s0 + self.c0
        return profit

    def analyze(self):
        """Prints a summary of the strategy's characteristics."""
        print("\n--- Covered Call Strategy Analysis ---")
        print(f"  Initial Stock Price (S₀): ${self.s0:,.2f}")
        print(f"  Call Strike Price (X):   ${self.x:,.2f}")
        print(f"  Call Premium Rec'd (c₀): ${self.c0:,.2f}")
        print("-" * 38)
        print(f"  Maximum Gain per Share:  ${self.max_gain:,.2f}")
        print(f"  Maximum Loss per Share:  ${self.max_loss:,.2f} (if stock goes to zero)")
        print(f"  Breakeven Stock Price:   ${self.breakeven_price:,.2f}")
        print("-" * 38)