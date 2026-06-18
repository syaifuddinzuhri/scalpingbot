# EMA Cross + RSI Scalping Bot (MT5)

Bot trading otomatis untuk **XAUUSDm (Gold/USD)** di Exness berbasis strategi **EMA Crossover + RSI filter**, terkoneksi langsung ke MetaTrader 5 dengan notifikasi Telegram real-time.

---

## Struktur Project

```
ScalpingBot/
├── .env                        ← Kredensial & konfigurasi (jangan di-commit)
├── .gitignore
├── main.py                     ← Entry point: python main.py
├── requirements.txt
├── data/
│   ├── trades.csv              ← Log semua sinyal (auto-dibuat)
│   └── reports/
│       └── 2026-06-18.json     ← Report harian per tanggal (auto-dibuat)
└── src/
    ├── config.py               ← Baca semua nilai dari .env
    ├── bot.py                  ← Main loop
    ├── strategy.py             ← Logika EMA + RSI
    ├── mt5_connector.py        ← Koneksi & kirim order ke MT5
    ├── logger.py               ← Log sinyal ke data/trades.csv
    ├── position_monitor.py     ← Deteksi TP/SL hit
    ├── backtest.py             ← Backtest dari CSV historis
    ├── notifier/
    │   └── telegram.py         ← Kirim notifikasi Telegram
    └── report/
        └── daily.py            ← Simpan & kalkulasi report harian
```

---

## Setup

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

> **Catatan:** Library `MetaTrader5` hanya tersedia di **Windows**. Di Mac/Linux gunakan VM Windows atau Wine.

### 2. Isi file `.env`

Buka `.env` di root project dan isi sesuai akun kamu:

```env
# ── MT5 Account ──────────────────────────────────────────────
MT5_LOGIN=nomor_akun_exness
MT5_PASSWORD=password_mt5_kamu
MT5_SERVER=Exness-MT5Real        # Exness-MT5Trial untuk akun demo

# ── Trading ──────────────────────────────────────────────────
SYMBOL=XAUUSDm
TIMEFRAME=M5
LOT_SIZE=0.01
MAX_SPREAD_PIPS=3.0

# ── Telegram ─────────────────────────────────────────────────
TELEGRAM_TOKEN=isi_token_bot_telegram
TELEGRAM_CHAT_ID=isi_chat_id_kamu
```

> Nama server MT5 bisa dicek di: **MT5 → File → Open Account → cari "Exness"**

### 3. Jalankan bot

```bash
python main.py
```

---

## Logika Strategi

| Sinyal | Kondisi |
|--------|---------|
| **BUY**  | EMA(9) cross UP EMA(21) **dan** RSI < 70 |
| **SELL** | EMA(9) cross DOWN EMA(21) **dan** RSI > 30 |
| **HOLD** | Tidak ada crossover yang valid |

Filter sebelum order dikirim:
- Spread melebihi `MAX_SPREAD_PIPS` → skip
- Jumlah posisi terbuka mencapai `MAX_OPEN_TRADES` → skip

---

## Notifikasi Telegram

| Event | Pesan |
|-------|-------|
| Bot nyala | `🤖 Bot started — XAUUSDm M5` |
| Order masuk | `📊 BUY/SELL` + RSI, spread, SL, TP |
| Take Profit hit | `✅ TAKE PROFIT` + harga open/close, profit |
| Stop Loss hit | `❌ STOP LOSS` + harga open/close, profit |
| Bot berhenti | `🛑 Bot stopped` + summary TP/SL/win rate/total profit |

### Setup Telegram Bot
1. Chat `@BotFather` di Telegram → buat bot baru → salin **TOKEN**
2. Start chat dengan bot kamu
3. Buka `https://api.telegram.org/bot<TOKEN>/getUpdates` → salin **chat_id**
4. Isi keduanya di `.env`

---

## Penjelasan TIMEFRAME

| Nilai | Interval Candle | Cocok untuk |
|-------|-----------------|-------------|
| `M1`  | 1 menit | Scalping agresif, sinyal sering tapi banyak noise |
| `M5`  | 5 menit | **Default — scalping standar untuk Gold** |
| `M15` | 15 menit | Scalping konservatif, sinyal lebih bersih |
| `M30` | 30 menit | Swing intraday |
| `H1`  | 1 jam | Swing trading |

M5 direkomendasikan untuk XAUUSDm karena Gold bergerak cepat — M1 terlalu bising, M15 terlalu lambat untuk scalping.

---

## Report Harian

Setiap hari bot menyimpan `data/reports/YYYY-MM-DD.json` berisi:

```json
{
  "date": "2026-06-18",
  "symbol": "XAUUSDm",
  "total_open": 12,
  "total_closed": 10,
  "total_tp": 6,
  "total_sl": 4,
  "total_profit": 18.50,
  "win_rate_pct": 60.0
}
```

---

## Backtest

Export candle history dari MT5 ke CSV, lalu:

```bash
python -m src.backtest XAUUSDm_M5.csv
```

Output: total trade, win rate, total pips, tabel 20 trade terakhir.

---

## Semua Parameter `.env`

| Key | Default | Keterangan |
|-----|---------|-----------|
| `MT5_LOGIN` | `0` | Nomor akun MT5 |
| `MT5_PASSWORD` | — | Password MT5 |
| `MT5_SERVER` | `Exness-MT5Real` | Nama server broker |
| `SYMBOL` | `XAUUSDm` | Pair yang ditradingkan |
| `TIMEFRAME` | `M5` | Interval candle |
| `LOT_SIZE` | `0.01` | Ukuran lot per order |
| `MAX_SPREAD_PIPS` | `3.0` | Batas spread, order di-skip jika lebih |
| `EMA_FAST` | `9` | Periode EMA cepat |
| `EMA_SLOW` | `21` | Periode EMA lambat |
| `RSI_PERIOD` | `14` | Periode RSI |
| `RSI_OVERBOUGHT` | `70` | Batas atas RSI (filter BUY) |
| `RSI_OVERSOLD` | `30` | Batas bawah RSI (filter SELL) |
| `STOP_LOSS_PIPS` | `15` | Stop Loss dalam pip |
| `TAKE_PROFIT_PIPS` | `30` | Take Profit dalam pip (RR 1:2) |
| `MAX_OPEN_TRADES` | `3` | Maksimum posisi terbuka bersamaan |
| `SCAN_INTERVAL` | `5` | Jeda antar scan (detik) |

---

> **Gunakan akun demo terlebih dahulu.** Trading mengandung risiko kehilangan modal. Bot ini tidak menjamin profit.
