"""
Telegram notification module.

Setup:
  1. Buat bot via @BotFather → dapatkan TELEGRAM_TOKEN
  2. Start chat dengan bot → dapatkan TELEGRAM_CHAT_ID via:
       https://api.telegram.org/bot<TOKEN>/getUpdates
  3. Isi TELEGRAM_TOKEN dan TELEGRAM_CHAT_ID di src/config.py

Jika token kosong, notifikasi di-skip (silent mode).
"""

import urllib.request
import urllib.parse
import json

from src import config


def notify(message: str) -> bool:
    """
    Kirim pesan ke Telegram. Return True jika berhasil.
    Silent (return False) jika token belum dikonfigurasi.
    """
    token = config.TELEGRAM_TOKEN
    chat_id = config.TELEGRAM_CHAT_ID

    if not token or not chat_id:
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": message,
        "parse_mode": "Markdown",
    }

    try:
        data = urllib.parse.urlencode(payload).encode()
        req = urllib.request.Request(url, data=data, method="POST")
        with urllib.request.urlopen(req, timeout=5) as resp:
            result = json.loads(resp.read())
            return result.get("ok", False)
    except Exception as e:
        print(f"[TELEGRAM] Gagal kirim notifikasi: {e}")
        return False
