"""
Monitor posisi terbuka dan deteksi TP/SL hit.

Cara kerja:
- Simpan snapshot posisi setiap tick (ticket → {sl, tp, type})
- Jika tiket hilang dari posisi terbuka → cek history deals untuk hasil akhirnya
- Kirim notif Telegram TP ✅ atau SL ❌
"""

import MetaTrader5 as mt5
from datetime import datetime, timedelta

from src.notifier.telegram import notify
from src.report.daily import record_close
from src import config


def _fmt(amount: float) -> str:
    """Format angka ke currency akun, e.g. Rp 1.250.000 atau $12.50"""
    if config.ACCOUNT_CURRENCY == "IDR":
        return f"Rp {amount:,.0f}".replace(",", ".")
    return f"{amount:+.2f} {config.ACCOUNT_CURRENCY}"


# ticket_id → {"symbol", "type", "volume", "open_price", "sl", "tp"}
_open_positions: dict[int, dict] = {}


def _fetch_open() -> dict[int, dict]:
    positions = mt5.positions_get()
    if not positions:
        return {}
    result = {}
    for p in positions:
        result[p.ticket] = {
            "symbol":     p.symbol,
            "type":       "BUY" if p.type == mt5.ORDER_TYPE_BUY else "SELL",
            "volume":     p.volume,
            "open_price": p.price_open,
            "sl":         p.sl,
            "tp":         p.tp,
            "profit":     p.profit,
        }
    return result


def _get_deal_result(ticket: int) -> dict | None:
    """Ambil deal penutup dari history (5 menit terakhir)."""
    from_dt = datetime.now() - timedelta(minutes=5)
    deals = mt5.history_deals_get(from_dt, datetime.now())
    if not deals:
        return None
    for d in reversed(deals):
        if d.position_id == ticket and d.entry == mt5.DEAL_ENTRY_OUT:
            return {"profit": d.profit, "price": d.price, "reason": d.reason}
    return None


def sync():
    """
    Panggil sekali per loop. Deteksi posisi yang baru ditutup
    dan kirim notifikasi TP/SL.
    """
    global _open_positions

    current = _fetch_open()
    closed_tickets = set(_open_positions) - set(current)

    for ticket in closed_tickets:
        pos = _open_positions[ticket]
        deal = _get_deal_result(ticket)

        profit = deal["profit"] if deal else 0.0
        close_price = deal["price"] if deal else "?"

        if profit >= 0:
            emoji = "✅"
            label = "TAKE PROFIT"
        else:
            emoji = "❌"
            label = "STOP LOSS"

        profit_fmt = _fmt(profit)
        msg = (
            f"{emoji} *{label}* — {pos['symbol']}\n"
            f"Arah   : {pos['type']}\n"
            f"Open   : {pos['open_price']}\n"
            f"Close  : {close_price}\n"
            f"Profit : {profit_fmt}\n"
            f"Lot    : {pos['volume']}"
        )
        notify(msg)
        record_close(pos["symbol"], pos["type"], profit, label)
        print(f"[MONITOR] {label} {pos['symbol']} profit={profit_fmt}")

    _open_positions = current
