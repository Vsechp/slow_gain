# Bybit demo bot
Trend-following (EMA 20/50 + RSI), long-only. DEMO trading only (fake money).
    pip install -r requirements.txt
    python list_markets.py NVDA      # is there an NVDA market on Bybit?
    python backtest.py --symbol BTC/USDT:USDT --tf 1h --days 180
    BYBIT_KEY=... BYBIT_SECRET=... python bot.py --symbol BTC/USDT:USDT --tf 15m --usd 100
Keys must come from Bybit's *Demo Trading* mode. Never use real-money keys.
