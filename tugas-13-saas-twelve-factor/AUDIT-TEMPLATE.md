# Laporan Audit Twelve-Factor App — `bad_app.py`

**Kelompok:** [nama kelompok]

## Factor I — Codebase

**Temuan:** [apakah ada masalah terkait satu codebase/version control di sini atau di alur kerja kelompok kalian sendiri?]

**Perbaikan:** [...]

## Factor II — Dependencies

**Temuan:** [dependency apa yang dipakai tapi tidak dideklarasikan/dikunci versinya?]

**Perbaikan:** [tunjukkan isi `requirements.txt` yang kalian buat, dengan versi terkunci]

## Factor III — Config

**Temuan 1:** Kredensial, API key, dan endpoint layanan eksternal ditulis langsung (hardcoded) di dalam `app/bad_app.py`, yaitu:
1. `DATABASE_URL`, berisi string koneksi beserta username dan password database secara langsung **(postgresql://admin:SuperSecret123@db.internal.foodgo.com:5432/orders)**.
2. `PAYMENT_API_KEY`, berisi API key layanan pembayaran secara langsung **(sk_live_4f9a8b2c1d3e4f5a6b7c8d9e0f1a2b3c)**.
3. `URL Endpoint Payment Gateway`, alamat **(https://api.paymentgateway.example.com/v1/notify)** ditulis langsung di dalam fungsi `kirim_notifikasi_pembayaran()`.
4. `Kredensiial Bocor dari Output`, **print(f"Menghubungkan ke database: {DATABASE_URL}")** ikut memprint seluruh `DATABASE_URL` termasuk password ke log.

**Perbaikan 1:**
1. Memindahkan `DATABASE_URL`, `PAYMENT_API_KEY`, dan `PAYMENT_NOTIFY_URL` ke **environment variable** (.env) dan membacanya di `app/fixed_app.py` menggunakan `os.getenv()`.
2. Menambahkan pengecekan saat aplikasi dijalankan, jika ada environment variable wajib yang belum diisi atau kosong, aplikasi  berhenti dengan pesan error variabel belum lengkap.
3. Tidak lagi mencetak nilai mentah `DATABASE_URL` ke terminal/log agar password dan user tidak bocor.
4. Menyediakan `app/.env.example` berisi daftar nama variabel dengan isi palsu untuk panduan konfigurasi lokal untuk tim.
5. Memastikan file `.env` (yang nilainya asli) masuk ke `.gitignore` agar tidak ter-commit ke repo, sedangkan `app/.env.example` tidak perlu.

**Temuan 2:** [path lokal apa yang hardcoded?]
**Perbaikan 2:** [...]


## Ringkasan Perubahan di `fixed_app.py`

[Daftar singkat semua perubahan dibanding `bad_app.py`]
