"""
Simple backtest on historical CSV data (no MT5 required).

Export candles from MT5:
  File → Open Data Folder → history/<server>/<symbol><TF>.csv
  or use the built-in Export function in the chart.

Expected CSV columns (MetaTrader default export):
  <DATE>,<TIME>,<OPEN>,<HIGH>,<LOW>,<CLOSE>,<TICKVOL>,<VOL>,<SPREAD>

Usage:
    python backtest.py EURUSD_M1.csv
"""

import sys
import pandas as pd
import numpy as np
from strategy import analyze
from config import STOP_LOSS_PIPS, TAKE_PROFIT_PIPS, LOT_SIZE


def load_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, sep="\t" if "\t" in open(path).readline() else ",")
    df.columns = [c.strip("<>").lower() for c in df.columns]

    # handle MT5 export with separate date+time columns
    if "date" in df.columns and "time" in df.columns:
        df["datetime"] = pd.to_datetime(df["date"] + " " + df["time"])
        df.drop(columns=["date", "time"], inplace=True)
    elif "datetime" in df.columns:
        df["datetime"] = pd.to_datetime(df["datetime"])

    df.set_index("datetime", inplace=True)
    df.rename(columns={"open": "open", "high": "high",
                       "low": "low", "close": "close"}, inplace=True)
    return df[["open", "high", "low", "close"]]


def run_backtest(df: pd.DataFrame) -> dict:
    pip = 0.0001  # adjust for JPY pairs: 0.01

    trades = []
    for i in range(50, len(df)):
        window = df.iloc[:i]
        result = analyze(window)
        signal = result["signal"]
        if signal == "HOLD":
            continue

        entry = df["close"].iloc[i]
        sl_price = entry - STOP_LOSS_PIPS * pip if signal == "BUY" else entry + STOP_LOSS_PIPS * pip
        tp_price = entry + TAKE_PROFIT_PIPS * pip if signal == "BUY" else entry - TAKE_PROFIT_PIPS * pip

        # simulate on remaining candles
        outcome = "open"
        for j in range(i + 1, min(i + 500, len(df))):
            high = df["high"].iloc[j]
            low  = df["low"].iloc[j]
            if signal == "BUY":
                if low <= sl_price:
                    outcome = "SL"
                    break
                if high >= tp_price:
                    outcome = "TP"
                    break
            else:
                if high >= sl_price:
                    outcome = "SL"
                    break
                if low <= tp_price:
                    outcome = "TP"
                    break

        if outcome != "open":
            pnl = TAKE_PROFIT_PIPS if outcome == "TP" else -STOP_LOSS_PIPS
            trades.append({"time": df.index[i], "signal": signal,
                           "outcome": outcome, "pnl_pips": pnl})

    if not trades:
        return {"total": 0}

    tdf = pd.DataFrame(trades)
    wins = (tdf["outcome"] == "TP").sum()
    total = len(tdf)
    win_rate = wins / total * 100
    total_pips = tdf["pnl_pips"].sum()
    avg_pips = tdf["pnl_pips"].mean()

    print(f"\n{'='*50}")
    print(f"  BACKTEST RESULTS")
    print(f"{'='*50}")
    print(f"  Total trades : {total}")
    print(f"  Wins / Losses: {wins} / {total - wins}")
    print(f"  Win rate     : {win_rate:.1f}%")
    print(f"  Total pips   : {total_pips:.1f}")
    print(f"  Avg pips/trade: {avg_pips:.1f}")
    print(f"{'='*50}\n")
    print(tdf.tail(20).to_string(index=False))
    return {"total": total, "win_rate": win_rate, "total_pips": total_pips}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python backtest.py <path_to_csv>")
        sys.exit(1)
    data = load_csv(sys.argv[1])
    print(f"Loaded {len(data)} candles from {sys.argv[1]}")
    run_backtest(data)
