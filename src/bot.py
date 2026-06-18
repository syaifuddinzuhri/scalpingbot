"""
Main bot loop — EMA Cross + RSI scalping bot for MetaTrader 5.

Usage (from project root):
    python -m src.bot
"""

import time
from datetime import datetime

from src import config
from src import logger
from src import mt5_connector as mt5c
from src.strategy import analyze
from src.notifier.telegram import notify
from src.report.daily import record_trade, save_daily_report
from src import position_monitor


def print_status(signal_data: dict, spread: float, open_trades: int):
    ts = datetime.now().strftime("%H:%M:%S")
    sig = signal_data["signal"]
    color = {"BUY": "\033[92m", "SELL": "\033[91m", "HOLD": "\033[93m"}.get(sig, "")
    reset = "\033[0m"
    print(
        f"[{ts}] {config.SYMBOL} | "
        f"EMA({config.EMA_FAST})={signal_data['ema_fast']} "
        f"EMA({config.EMA_SLOW})={signal_data['ema_slow']} | "
        f"RSI={signal_data['rsi']} | "
        f"Spread={spread}pip | "
        f"OpenTrades={open_trades} | "
        f"Signal={color}{sig}{reset}"
    )


def run():
    print("=" * 60)
    print("  EMA Cross + RSI Scalping Bot")
    print(f"  Symbol   : {config.SYMBOL}  |  TF: {config.TIMEFRAME}")
    print(f"  EMA      : {config.EMA_FAST}/{config.EMA_SLOW}  |  RSI period: {config.RSI_PERIOD}")
    print(f"  SL/TP    : {config.STOP_LOSS_PIPS}/{config.TAKE_PROFIT_PIPS} pips")
    print(f"  Lot      : {config.LOT_SIZE}")
    print("=" * 60)

    if not mt5c.connect():
        print("[BOT] Cannot connect to MT5. Exiting.")
        return

    notify(f"🤖 Bot started — {config.SYMBOL} {config.TIMEFRAME}")

    try:
        while True:
            try:
                df = mt5c.get_candles(config.SYMBOL, config.TIMEFRAME)
                signal_data = analyze(df)
                spread = mt5c.get_spread_pips(config.SYMBOL)
                open_trades = mt5c.count_open_trades(config.SYMBOL)

                print_status(signal_data, spread, open_trades)

                action_taken = False
                signal = signal_data["signal"]

                if signal in ("BUY", "SELL"):
                    if spread > config.MAX_SPREAD_PIPS:
                        print(f"[BOT] Spread too high ({spread} pips) — skip")
                    elif open_trades >= config.MAX_OPEN_TRADES:
                        print(f"[BOT] Max open trades reached ({open_trades}) — skip")
                    else:
                        action_taken = mt5c.place_order(
                            config.SYMBOL, signal, config.LOT_SIZE,
                            config.STOP_LOSS_PIPS, config.TAKE_PROFIT_PIPS,
                        )
                        if action_taken:
                            notify(
                                f"📊 *{signal}* {config.SYMBOL}\n"
                                f"RSI: {signal_data['rsi']} | Spread: {spread}pip\n"
                                f"SL: {config.STOP_LOSS_PIPS}p  TP: {config.TAKE_PROFIT_PIPS}p"
                            )

                logger.log(
                    config.SYMBOL, signal,
                    signal_data["ema_fast"], signal_data["ema_slow"], signal_data["rsi"],
                    spread, action_taken,
                )

                if action_taken:
                    record_trade(signal, action_taken)

                # cek TP/SL hit dari posisi sebelumnya
                position_monitor.sync()

            except Exception as e:
                print(f"[BOT] Error in loop: {e}")

            time.sleep(config.SCAN_INTERVAL)

    except KeyboardInterrupt:
        print("\n[BOT] Stopped by user.")
        report = save_daily_report()
        notify(
            f"🛑 *Bot stopped* — {config.SYMBOL}\n"
            f"Total order masuk : {report['total_open']}\n"
            f"Total closed      : {report['total_closed']}\n"
            f"✅ TP : {report['total_tp']}  ❌ SL : {report['total_sl']}\n"
            f"Win rate : {report.get('win_rate_pct', 0)}%\n"
            f"Profit hari ini : Rp {report['total_profit']:,.0f}".replace(",", ".")
        )
    finally:
        mt5c.disconnect()


if __name__ == "__main__":
    run()
