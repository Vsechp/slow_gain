"""Backtest on real Bybit candles (public data, no keys needed).
python backtest.py --symbol BTC/USDT:USDT --tf 1h --days 180"""
import argparse, time
import ccxt, pandas as pd
from strategy import signals

FEE = 0.00055  # Bybit taker fee per side (approx)

def fetch(symbol, tf, days):
    ex = ccxt.bybit()
    since = ex.milliseconds() - days * 86400_000
    rows = []
    while since < ex.milliseconds():
        batch = ex.fetch_ohlcv(symbol, tf, since=since, limit=1000)
        if not batch: break
        rows += batch
        since = batch[-1][0] + 1
        time.sleep(ex.rateLimit / 1000)
    df = pd.DataFrame(rows, columns=["ts", "open", "high", "low", "close", "vol"]).drop_duplicates("ts")
    df.index = pd.to_datetime(df["ts"], unit="ms")
    return df

def run(df, **kw):
    pos = signals(df, **kw).shift(1).fillna(0)          # act on next candle: no look-ahead
    ret = df["close"].pct_change().fillna(0) * pos
    ret -= pos.diff().abs().fillna(0) * FEE             # fees on every entry/exit
    eq = (1 + ret).cumprod()
    bh = df["close"] / df["close"].iloc[0]
    dd = (eq / eq.cummax() - 1).min()
    trades = int((pos.diff().abs() > 0).sum() // 2)
    return dict(strategy=f"{eq.iloc[-1]-1:+.1%}", buy_and_hold=f"{bh.iloc[-1]-1:+.1%}",
                max_drawdown=f"{dd:.1%}", trades=trades)

if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--symbol", default="BTC/USDT:USDT"); a.add_argument("--tf", default="1h")
    a.add_argument("--days", type=int, default=180)
    a = a.parse_args()
    print(run(fetch(a.symbol, a.tf, a.days)))
