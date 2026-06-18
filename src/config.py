"""
Semua konfigurasi dibaca dari .env di root project.
Jangan hardcode nilai apapun di file ini.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")

# ── MT5 Account ───────────────────────────────────────────────
MT5_LOGIN    = int(os.getenv("MT5_LOGIN", "0"))
MT5_PASSWORD = os.getenv("MT5_PASSWORD", "")
MT5_SERVER   = os.getenv("MT5_SERVER", "Exness-MT5Real")

# ── Trading ───────────────────────────────────────────────────
SYMBOL          = os.getenv("SYMBOL", "XAUUSDm")   # Gold/USD di Exness
TIMEFRAME       = os.getenv("TIMEFRAME", "M5")
LOT_SIZE        = float(os.getenv("LOT_SIZE", "0.01"))
MAX_SPREAD_PIPS = float(os.getenv("MAX_SPREAD_PIPS", "3.0"))

# ── Strategy (ubah langsung di sini atau tambahkan ke .env) ───
EMA_FAST       = int(os.getenv("EMA_FAST", "9"))
EMA_SLOW       = int(os.getenv("EMA_SLOW", "21"))
RSI_PERIOD     = int(os.getenv("RSI_PERIOD", "14"))
RSI_OVERBOUGHT = int(os.getenv("RSI_OVERBOUGHT", "70"))
RSI_OVERSOLD   = int(os.getenv("RSI_OVERSOLD", "30"))

# ── Risk Management ───────────────────────────────────────────
STOP_LOSS_PIPS   = int(os.getenv("STOP_LOSS_PIPS", "15"))
TAKE_PROFIT_PIPS = int(os.getenv("TAKE_PROFIT_PIPS", "30"))
MAX_OPEN_TRADES  = int(os.getenv("MAX_OPEN_TRADES", "3"))

# ── Loop ──────────────────────────────────────────────────────
SCAN_INTERVAL = int(os.getenv("SCAN_INTERVAL", "5"))

# ── Account ───────────────────────────────────────────────────
ACCOUNT_CURRENCY = os.getenv("ACCOUNT_CURRENCY", "IDR")

# ── Telegram ──────────────────────────────────────────────────
TELEGRAM_TOKEN   = os.getenv("TELEGRAM_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
