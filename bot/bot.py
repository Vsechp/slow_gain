"""Bybit DEMO trading bot. Uses Bybit Demo Trading (fake money) - NOT real funds.
1) Bybit -> switch to 'Demo Trading' -> create API key there.
2) export BYBIT_KEY=... BYBIT_SECRET=...
3) python bot.py --symbol BTC/USDT:USDT --tf 15m --usd 100
Without keys it runs in DRY mode: only prints what it would do."""
import argparse, os, time, datetime as dt
import ccxt, pandas as pd
from strategy import signals

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--symbol", default="BTC/USDT:USDT"); a.add_argument("--tf", default="15m")
    a.add_argument("--usd", type=float, default=100, help="position size in USDT")
    a = a.parse_args()
    key, sec = os.getenv("BYBIT_KEY"), os.getenv("BYBIT_SECRET")
    ex = ccxt.bybit({"apiKey": key, "secret": sec, "options": {"defaultType": "swap"}})
    ex.enable_demo_trading(True)                     # <- demo only, never mainnet
    live = bool(key and sec)
    print(f"{'DEMO-TRADING' if live else 'DRY'} | {a.symbol} {a.tf} | {a.usd} USDT")
    in_pos = False
    while True:
        try:
            c = ex.fetch_ohlcv(a.symbol, a.tf, limit=200)[:-1]      # closed candles only
            df = pd.DataFrame(c, columns=["ts", "open", "high", "low", "close", "vol"])
            want = bool(signals(df).iloc[-1]); px = df["close"].iloc[-1]
            if want != in_pos:
                qty = float(ex.amount_to_precision(a.symbol, a.usd / px))
                side = "buy" if want else "sell"
                print(dt.datetime.now(), side.upper(), qty, "@", px)
                if live:
                    ex.create_order(a.symbol, "market", side, qty, params={"reduceOnly": not want})
                in_pos = want
        except Exception as e:
            print("error:", e)
        time.sleep(60)

if __name__ == "__main__":
    main()
