# English comments inside code
from quant_strategies.instruments.stock import Stock

aapl = Stock("AAPL", currency="USD")   # snapshot: connects briefly, loads price/history, disconnects

# Covered Call (1 contract, multiplier=100 -> 100 shares)
cc = aapl.covered_call(strike=255, expiry="2025-10-24", call_price=2.10, contracts=1)
ST, pnl = cc.payoff_profile(200, 300)
print("Breakevens:", cc.breakevens(200, 300))
print("Max P/L:", cc.max_profit_loss(200, 300))

# Protective Put
pp = aapl.protective_put(strike=240, expiry="2025-10-24", put_price=2.50, contracts=1)
print("PP Breakevens:", pp.breakevens(200, 300))

# Collar (Zero-Cost nahelegen: call_price ≈ put_price)
col = aapl.collar(put_strike=240, call_strike=260, expiry="2025-10-24", put_price=2.50, call_price=2.40)
print("Collar Max P/L:", col.max_profit_loss(200, 300))
