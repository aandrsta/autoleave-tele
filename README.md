# 🤖 Telegram Leave Bot

Bot otomatis untuk leave grup/channel Telegram secara massal dengan fitur filtering dan pengecualian.

## ✨ Fitur

- 🎯 **Dual Mode**: Pilih scan GRUP atau CHANNEL
- 📊 **Smart Filtering**: Filter berdasarkan member count, last activity, dan keyword
- 🔢 **Selective Leave**: Kecualikan nomor tertentu dari proses leave
- ⚡ **Batch Processing**: Proses maksimal 30 grup/channel per sesi
- 🛡️ **Admin Protection**: Otomatis skip grup/channel yang kamu admin
- ⏱️ **Rate Limiting**: Delay antar proses untuk menghindari spam detection

## 📋 Requirements

```bash
pip install telethon
```

## 🚀 Setup

1. **Clone repository**
   ```bash
   git clone https://github.com/username/telegram-leave-bot.git
   cd telegram-leave-bot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Dapatkan API Credentials**
   - Buka https://my.telegram.org
   - Login dengan nomor Telegram kamu
   - Pergi ke "API Development Tools"
   - Buat aplikasi baru untuk dapatkan `api_id` dan `api_hash`

4. **Edit konfigurasi**
   
   Buka file `telegram_leave_advanced.py` dan isi:
   ```python
   api_id = YOUR_API_ID
   api_hash = "YOUR_API_HASH"
   ```

## 🎮 Cara Pakai

```bash
python telegram_leave_advanced.py
```

### Mode 1: Scan GRUP

1. Pilih mode **1** saat diminta
2. Bot akan scan semua grup yang:
   - Member > 300
   - Kamu bukan admin
   - Tidak ada aktivitas dari kamu dalam 30 hari terakhir
   - Tidak mengandung keyword yang di-skip
3. Maksimal 30 grup pertama akan ditampilkan
4. Input nomor yang mau **dikecualikan** (tidak di-leave)
5. Konfirmasi untuk mulai proses leave

### Mode 2: Scan CHANNEL

1. Pilih mode **2** saat diminta
2. Bot akan scan semua channel yang:
   - Kamu bukan admin
   - Tidak mengandung keyword yang di-skip
3. Maksimal 30 channel pertama akan ditampilkan
4. Input nomor yang mau **dikecualikan** (tidak di-leave)
5. Konfirmasi untuk mulai proses leave

### Format Input Pengecualian

Kamu bisa pakai format berikut untuk mengecualikan nomor:

| Input | Arti |
|-------|------|
| `1,3,5` | Kecualikan nomor 1, 3, dan 5 |
| `5-8` | Kecualikan nomor 5 sampai 8 |
| `1,3,5-8,12` | Kombinasi (kecualikan 1, 3, 5, 6, 7, 8, 12) |
| *(kosong)* | Leave semua |

## ⚙️ Konfigurasi

Edit variabel di bagian `KONFIGURASI`:

```python
DAYS = 30                    # Batas hari inaktivitas (untuk grup)
MEMBER_LIMIT = 300           # Minimal member untuk di-scan (untuk grup)
SCAN_LIMIT = 500             # Jumlah pesan yang di-scan untuk cek aktivitas
DELAY = 5                    # Delay antar leave (detik)
MAX_DISPLAY = 30             # Maksimal channel/grup yang ditampilkan

# Keyword untuk di-skip (lowercase)
SKIP_KEYWORDS = ['discountfess', 'gamereff', 'house of wizard', 'kkn']
```

## 📝 Contoh Output

```
============================================================
TELEGRAM LEAVE BOT
============================================================

Pilih mode:
1. Scan GRUP
2. Scan CHANNEL

Pilih (1/2): 2

============================================================
SCANNING CHANNEL...
============================================================

============================================================
DITEMUKAN 45 CHANNEL
MENAMPILKAN 30 CHANNEL PERTAMA:
============================================================

1. Channel Spam
   Members: 12453

2. Channel Promo
   Members: 8721

...

============================================================
KECUALIKAN NOMOR
============================================================
Masukkan nomor yang TIDAK MAU di-leave
Format: 1,3,5-8 atau kosongkan jika mau leave semua

Nomor yang dikecualikan: 1,5-8

============================================================
SUMMARY
============================================================
Total CHANNEL yang akan di-leave: 25
Total CHANNEL yang dikecualikan: 5

Dikecualikan:
  - Channel Spam
  - Channel Promo
  ...

Lanjutkan leave? (yes/no): yes
```

## ⚠️ Peringatan

- **Rate Limiting**: Jangan set `DELAY` terlalu kecil (<3 detik) untuk menghindari spam detection
- **Maksimal 30**: Bot hanya proses 30 grup/channel per sesi untuk keamanan
- **Backup**: Catat dulu grup/channel penting sebelum menjalankan bot
- **Session File**: File `userbot_session.session` berisi login kamu, jangan share!

## 🔒 Keamanan

- ✅ Bot tidak menyimpan data ke server manapun
- ✅ API credentials dan session tersimpan lokal
- ✅ Tidak ada logging aktivitas ke pihak ketiga
- ⚠️ Jangan share file `userbot_session.session` ke siapapun

## 🐛 Troubleshooting

### Error: "FloodWaitError"
Bot di-rate limit oleh Telegram. Tunggu beberapa jam atau naikkan `DELAY`.

### Error: "SessionPasswordNeededError"
Akun kamu pakai 2FA. Input password saat diminta.

### Channel tidak muncul di list
Cek apakah:
- Kamu admin di channel tersebut (otomatis di-skip)
- Nama channel mengandung keyword di `SKIP_KEYWORDS`

## 📄 License

MIT License - Bebas dipakai dan dimodifikasi

## 🤝 Contributing

Pull request welcome! Untuk perubahan besar, buka issue dulu untuk diskusi.

## ⭐ Support

Kalau project ini membantu, kasih star ya! 

---

**Disclaimer**: Gunakan dengan bijak. Developer tidak bertanggung jawab atas penyalahgunaan bot ini.
