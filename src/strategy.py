"""
EMA Cross + RSI scalping strategy.

Signal rules
------------
BUY  : fast EMA crosses above slow EMA  AND  RSI < RSI_OVERBOUGHT
SELL : fast EMA crosses below slow EMA  AND  RSI > RSI_OVERSOLD
"""

import pandas as pd
import numpy as np
from config import EMA_FAST, EMA_SLOW, RSI_PERIOD, RSI_OVERBOUGHT, RSI_OVERSOLD


def _ema(series: pd.Series, period: int) -> pd.Series:
    return series.ewm(span=period, adjust=False).mean()


def _rsi(series: pd.Series, period: int) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(com=period - 1, adjust=False).mean()
    avg_loss = loss.ewm(com=period - 1, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def analyze(df: pd.DataFrame) -> dict:
    """
    Returns dict with keys:
      signal   : "BUY" | "SELL" | "HOLD"
      ema_fast : latest fast EMA value
      ema_slow : latest slow EMA value
      rsi      : latest RSI value
    """
    if df.empty or len(df) < max(EMA_SLOW, RSI_PERIOD) + 2:
        return {"signal": "HOLD", "ema_fast": None, "ema_slow": None, "rsi": None}

    close = df["close"]

    ema_fast = _ema(close, EMA_FAST)
    ema_slow = _ema(close, EMA_SLOW)
    rsi = _rsi(close, RSI_PERIOD)

    # crossover detection on last two candles (index -2 is closed, -1 is current)
    prev_fast, curr_fast = ema_fast.iloc[-2], ema_fast.iloc[-1]
    prev_slow, curr_slow = ema_slow.iloc[-2], ema_slow.iloc[-1]
    curr_rsi = rsi.iloc[-1]

    cross_up   = prev_fast <= prev_slow and curr_fast > curr_slow
    cross_down = prev_fast >= prev_slow and curr_fast < curr_slow

    if cross_up and curr_rsi < RSI_OVERBOUGHT:
        signal = "BUY"
    elif cross_down and curr_rsi > RSI_OVERSOLD:
        signal = "SELL"
    else:
        signal = "HOLD"

    return {
        "signal":   signal,
        "ema_fast": round(curr_fast, 5),
        "ema_slow": round(curr_slow, 5),
        "rsi":      round(curr_rsi, 2),
    }
