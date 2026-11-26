import pandas as pd

def signals(df: pd.DataFrame, fast=20, slow=50, rsi_n=14, rsi_max=70) -> pd.Series:
    """1 = long, 0 = flat. Trend following: fast EMA > slow EMA and RSI not overbought."""
    c = df["close"]
    ef, es = c.ewm(span=fast, adjust=False).mean(), c.ewm(span=slow, adjust=False).mean()
    d = c.diff()
    up = d.clip(lower=0).ewm(alpha=1 / rsi_n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / rsi_n, adjust=False).mean()
    rsi = 100 - 100 / (1 + up / dn.replace(0, 1e-12))
    return ((ef > es) & (rsi < rsi_max)).astype(int)
