# Telegram Leave Bot

Bot otomatis untuk leave grup/channel Telegram secara massal dengan fitur filtering dan pengecualian.

## Requirements

```bash
pip install telethon
```

## Setup

1. **Clone repository**
   ```bash
   git clone https://github.com/aandrsta/autoleave-tele.git && cd autoleave-tele
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Dapatkan API Credentials**
   - Buka https://my.telegram.org
   - Login dengan nomor Telegram
   - Pergi ke "API Development Tools"
   - Buat aplikasi baru untuk dapatkan `api_id` dan `api_hash`

4. **Edit konfigurasi**
   
   Buka file `main.py` dan isi:
   ```python
   api_id = YOUR_API_ID
   api_hash = "YOUR_API_HASH"
   ```

## Cara Pakai

```bash
python main.py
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

### Mode 3: Scan SEMUA CHAT (Grup, Channel, Private, Bot — Pilih & Hapus)

1. Pilih mode **3** saat diminta
2. Bot akan scan **semua chat** (Grup, Channel, Private Chat, Bot, dan Deleted Account), otomatis melewati Saved Messages, notifikasi resmi Telegram (`777000`), dan keyword yang di-skip
3. Maksimal 30 chat pertama akan ditampilkan lengkap dengan label tipe (`[GRUP]`, `[CHANNEL]`, `[PRIVATE]`, `[BOT]`, `[DELETED]`) dan tanggal chat terakhir
4. Input nomor chat yang **ingin dihapus** (contoh: `1,3,5-8`, `all` untuk semua, atau kosongkan untuk batal)
5. Konfirmasi untuk mulai proses hapus chat (untuk grup/channel, menghapus chat dari daftar sekaligus leave)

### Mode 4: Auto Hapus DELETED ACCOUNT

1. Pilih mode **4** saat diminta
2. Bot akan scan semua private chat dengan akun yang sudah terhapus (`Deleted Account`)
3. Daftar akun terhapus yang ditemukan akan ditampilkan
4. Konfirmasi untuk otomatis menghapus semua chat Deleted Account tersebut

### Format Input Pengecualian

Kamu bisa pakai format berikut untuk mengecualikan nomor:

| Input | Arti |
|-------|------|
| `1,3,5` | Kecualikan nomor 1, 3, dan 5 |
| `5-8` | Kecualikan nomor 5 sampai 8 |
| `1,3,5-8,12` | Kombinasi (kecualikan 1, 3, 5, 6, 7, 8, 12) |
| *(kosong)* | Leave semua |

## Kustom Konfigurasi

Edit variabel di bagian `KONFIGURASI`:

```python
DAYS = 30                    # Batas hari inaktivitas (untuk grup)
MEMBER_LIMIT = 300           # Minimal member untuk di-scan (untuk grup)
SCAN_LIMIT = 500             # Jumlah pesan yang di-scan untuk cek aktivitas
DELAY = 5                    # Delay antar leave (detik)
MAX_DISPLAY = 30             # Maksimal channel/grup yang ditampilkan

# Keyword untuk di-skip (lowercase)
SKIP_KEYWORDS = ['family', 'important', 'education']
```

## Peringatan

- **Rate Limiting**: Jangan set `DELAY` terlalu kecil (<3 detik) untuk menghindari spam detection
- **Maksimal 30**: Bot hanya proses 30 grup/channel per sesi untuk keamanan
- **Backup**: Catat dulu grup/channel penting sebelum menjalankan bot

## Keamanan

- ✅ Bot tidak menyimpan data ke server manapun
- ✅ API credentials dan session tersimpan lokal
- ✅ Tidak ada logging aktivitas ke pihak ketiga
---

**Disclaimer**: Gunakan dengan bijak. Developer tidak bertanggung jawab atas penyalahgunaan bot ini.
