"""
MetaTrader 5 connection and order management.
"""

import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime
from config import MT5_LOGIN, MT5_PASSWORD, MT5_SERVER


TIMEFRAME_MAP = {
    "M1":  mt5.TIMEFRAME_M1,
    "M5":  mt5.TIMEFRAME_M5,
    "M15": mt5.TIMEFRAME_M15,
    "M30": mt5.TIMEFRAME_M30,
    "H1":  mt5.TIMEFRAME_H1,
    "H4":  mt5.TIMEFRAME_H4,
    "D1":  mt5.TIMEFRAME_D1,
}


def connect() -> bool:
    if not mt5.initialize():
        print(f"[MT5] initialize() failed: {mt5.last_error()}")
        return False
    if MT5_LOGIN:
        ok = mt5.login(MT5_LOGIN, password=MT5_PASSWORD, server=MT5_SERVER)
        if not ok:
            print(f"[MT5] login failed: {mt5.last_error()}")
            mt5.shutdown()
            return False
    info = mt5.account_info()
    print(f"[MT5] Connected — account {info.login} | balance {info.balance} {info.currency}")
    return True


def disconnect():
    mt5.shutdown()
    print("[MT5] Disconnected.")


def get_candles(symbol: str, timeframe: str, count: int = 200) -> pd.DataFrame:
    tf = TIMEFRAME_MAP.get(timeframe, mt5.TIMEFRAME_M1)
    rates = mt5.copy_rates_from_pos(symbol, tf, 0, count)
    if rates is None or len(rates) == 0:
        return pd.DataFrame()
    df = pd.DataFrame(rates)
    df["time"] = pd.to_datetime(df["time"], unit="s")
    df.set_index("time", inplace=True)
    return df


def get_spread_pips(symbol: str) -> float:
    tick = mt5.symbol_info_tick(symbol)
    info = mt5.symbol_info(symbol)
    if tick is None or info is None:
        return 999.0
    spread = (tick.ask - tick.bid) / (10 ** -info.digits) / 10
    return round(spread, 2)


def count_open_trades(symbol: str) -> int:
    positions = mt5.positions_get(symbol=symbol)
    return len(positions) if positions else 0


def place_order(symbol: str, order_type: str, lot: float,
                sl_pips: float, tp_pips: float) -> bool:
    info = mt5.symbol_info(symbol)
    tick = mt5.symbol_info_tick(symbol)
    if info is None or tick is None:
        return False

    pip = 10 ** (-info.digits + 1)  # one pip value

    if order_type == "BUY":
        price = tick.ask
        sl = price - sl_pips * pip
        tp = price + tp_pips * pip
        mt5_type = mt5.ORDER_TYPE_BUY
    else:
        price = tick.bid
        sl = price + sl_pips * pip
        tp = price - tp_pips * pip
        mt5_type = mt5.ORDER_TYPE_SELL

    request = {
        "action":     mt5.TRADE_ACTION_DEAL,
        "symbol":     symbol,
        "volume":     lot,
        "type":       mt5_type,
        "price":      price,
        "sl":         round(sl, info.digits),
        "tp":         round(tp, info.digits),
        "deviation":  10,
        "magic":      202406,
        "comment":    "EMA+RSI scalp",
        "type_time":  mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }

    result = mt5.order_send(request)
    if result.retcode == mt5.TRADE_RETCODE_DONE:
        print(f"[ORDER] {order_type} {lot} {symbol} @ {price:.5f}  SL={sl:.5f}  TP={tp:.5f}")
        return True
    else:
        print(f"[ORDER] Failed retcode={result.retcode}  {result.comment}")
        return False
