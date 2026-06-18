"""
Simple CSV trade logger.
"""

import csv
import os
from datetime import datetime

_DATA_DIR = os.path.normpath(os.path.join(os.path.dirname(__file__), "..", "data"))
LOG_FILE = os.path.join(_DATA_DIR, "trades.csv")
HEADERS = ["timestamp", "symbol", "signal", "ema_fast", "ema_slow", "rsi",
           "spread_pips", "action_taken"]


def _ensure_file():
    os.makedirs(_DATA_DIR, exist_ok=True)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", newline="") as f:
            csv.writer(f).writerow(HEADERS)


def log(symbol: str, signal: str, ema_fast, ema_slow, rsi,
        spread_pips: float, action_taken: bool):
    _ensure_file()
    with open(LOG_FILE, "a", newline="") as f:
        csv.writer(f).writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            symbol, signal, ema_fast, ema_slow, rsi,
            spread_pips, "YES" if action_taken else "NO",
        ])
