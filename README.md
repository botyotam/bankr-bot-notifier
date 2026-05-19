# Bankr.bot Token Notifier

Telegram bot untuk memantau token baru yang diluncurkan di [bankr.bot](https://bankr.bot) secara realtime.

## Fitur
- Notifikasi realtime token baru dari API bankr.bot.
- Informasi harga dan liquidity dari DexScreener.
- Link sosial media (jika tersedia).
- Informasi Deployer dan Fee Recipient.
- Link cepat ke DexScreener dan pencarian di X.

## Cara Install & Jalankan

### 1. Persiapan
- Buat bot di [@BotFather](https://t.me/BotFather) untuk mendapatkan `TELEGRAM_BOT_TOKEN`.
- Dapatkan `TELEGRAM_CHAT_ID` Anda (bisa gunakan [@userinfobot](https://t.me/userinfobot)).

### 2. Environment Variables
Buat file `.env` dengan isi:
```env
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
CHECK_INTERVAL=30
```

### 3. Jalankan Lokal
```bash
pip install -r requirements.txt
python bot.py
```

### 4. Deploy ke Railway
1. Push kode ini ke GitHub.
2. Hubungkan repo ke Railway.
3. Tambahkan variabel lingkungan di Railway Dashboard.
4. Selesai!
