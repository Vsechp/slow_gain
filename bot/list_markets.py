"""Find tickers on Bybit, e.g. python list_markets.py NVDA"""
import sys, ccxt
q = (sys.argv[1] if len(sys.argv) > 1 else "NVDA").upper()
print([s for s in ccxt.bybit().load_markets() if q in s] or "not found")
