"""
Daily trade report — simpan ke data/reports/<YYYY-MM-DD>.json
"""

import json
import os
from datetime import datetime

from src import config

REPORTS_DIR = os.path.normpath(os.path.join(
    os.path.dirname(__file__), "..", "..", "data", "reports"
))


def _today() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def _report_path(date: str) -> str:
    return os.path.join(REPORTS_DIR, f"{date}.json")


def _load(date: str) -> dict:
    path = _report_path(date)
    if os.path.exists(path):
        with open(path) as f:
            return json.load(f)
    return {
        "date":         date,
        "symbol":       config.SYMBOL,
        "timeframe":    config.TIMEFRAME,
        "total_open":   0,
        "total_closed": 0,
        "total_tp":     0,
        "total_sl":     0,
        "total_profit": 0.0,
        "buy_trades":   0,
        "sell_trades":  0,
        "trades":       [],
        "closes":       [],
    }


def _save(data: dict):
    os.makedirs(REPORTS_DIR, exist_ok=True)
    with open(_report_path(data["date"]), "w") as f:
        json.dump(data, f, indent=2)


def record_trade(signal: str, executed: bool):
    """Catat order baru yang masuk."""
    date = _today()
    report = _load(date)
    report["trades"].append({
        "time":     datetime.now().strftime("%H:%M:%S"),
        "signal":   signal,
        "executed": executed,
    })
    if executed:
        report["total_open"] += 1
        if signal == "BUY":
            report["buy_trades"] += 1
        elif signal == "SELL":
            report["sell_trades"] += 1
    _save(report)


def record_close(symbol: str, direction: str, profit: float, result: str):
    """Catat posisi yang ditutup (TP atau SL)."""
    date = _today()
    report = _load(date)
    report["closes"].append({
        "time":      datetime.now().strftime("%H:%M:%S"),
        "symbol":    symbol,
        "direction": direction,
        "result":    result,        # "TAKE PROFIT" | "STOP LOSS"
        "profit":    round(profit, 2),
    })
    report["total_closed"] += 1
    report["total_profit"] = round(report["total_profit"] + profit, 2)
    if result == "TAKE PROFIT":
        report["total_tp"] += 1
    else:
        report["total_sl"] += 1
    _save(report)


def save_daily_report() -> dict:
    """Finalisasi dan simpan summary laporan hari ini."""
    date = _today()
    report = _load(date)
    closed = report["total_closed"]
    tp = report["total_tp"]
    win_rate = (tp / closed * 100) if closed else 0.0
    report["win_rate_pct"] = round(win_rate, 1)
    report["saved_at"] = datetime.now().strftime("%H:%M:%S")
    _save(report)
    print(f"[REPORT] Daily report saved → {_report_path(date)}")
    return report
