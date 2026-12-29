# Laporan Audit Twelve-Factor App — `bad_app.py`

**Kelompok:** [nama kelompok]

## Factor I — Codebase

**Temuan:** [apakah ada masalah terkait satu codebase/version control di sini atau di alur kerja kelompok kalian sendiri?]

**Perbaikan:** [...]

## Factor II — Dependencies

**Temuan:** Aplikasi mengimpor pustaka luar (`requests`) di dalam `bad_app.py` untuk memanggil API eksternal lewat `requests.post(...)`, tapi tidak ada file deklarasi dependency (`requirements.txt`) sama sekali di folder `app/`. Versi paketnya juga tidak dicatat atau dikunci di mana pun. Artinya, kode ini mengasumsikan `requests` sudah pasti terpasang di sistem tujuan. Begitu dipindahkan ke server baru atau `venv` kosong, aplikasi langsung gagal jalan (`ModuleNotFoundError`). Kalaupun diinstal manual pakai `pip install requests` tanpa versi terkunci, perbedaan versi antara laptop developer dan server produksi bisa memicu perubahan perilaku atau error yang susah dilacak.

**Perbaikan:** Membuat `app/requirements.txt` memakai hasil `pip freeze` dari `venv` baru yang masih kosong supaya `requests` dan seluruh *sub-dependency*-nya terkunci di versi spesifik (`==`). Pustaka bawaan Python yang dipakai saat perbaikan (`os`, `sys`, `logging`) sengaja tidak dimasukkan karena sudah tersedia langsung di runtime Python.

```text
certifi==2026.11.20
charset-normalizer==3.5.3
idna==3.22
requests==2.34.2
urllib3==2.8.1
```

## Factor III — Config

**Temuan 1:** Kredensial, API key, dan endpoint layanan eksternal ditulis langsung (hardcoded) di dalam `app/bad_app.py`, yaitu:
1. `DATABASE_URL`, berisi string koneksi beserta username dan password database secara langsung **(postgresql://admin:SuperSecret123@db.internal.foodgo.com:5432/orders)**.
2. `PAYMENT_API_KEY`, berisi API key layanan pembayaran secara langsung **(sk_live_4f9a8b2c1d3e4f5a6b7c8d9e0f1a2b3c)**.
3. `URL Endpoint Payment Gateway`, alamat **(https://api.paymentgateway.example.com/v1/notify)** ditulis langsung di dalam fungsi `kirim_notifikasi_pembayaran()`.
4. `Kredensiial Bocor dari Output`, **print(f"Menghubungkan ke database: {DATABASE_URL}")** ikut memprint seluruh `DATABASE_URL` termasuk password ke log.

**Perbaikan 1:**
1. Memindahkan `DATABASE_URL`, `PAYMENT_API_KEY`, dan `PAYMENT_NOTIFY_URL` ke **environment variable** (.env) dan membacanya di app/fixed_app.py menggunakan os.getenv() (nilai lokal diset di terminal atau lewat platform; file .env tidak dibaca otomatis karena tidak memakai python-dotenv).
2. Menambahkan pengecekan saat aplikasi dijalankan, jika ada environment variable wajib yang belum diisi atau kosong, aplikasi  berhenti dengan pesan error variabel belum lengkap.
3. Tidak lagi mencetak nilai mentah `DATABASE_URL` ke terminal/log agar password dan user tidak bocor.
4. Menyediakan `app/.env.example` berisi daftar nama variabel dengan isi palsu untuk panduan konfigurasi lokal untuk tim.
5. Memastikan file `.env` (yang nilainya asli) masuk ke `.gitignore` agar tidak ter-commit ke repo, sedangkan `app/.env.example` tidak perlu.

**Temuan 2:** Variabel `LOG_PATH` ditulis *hardcoded* memakai path absolut milik laptop satu developer: `"/Users/developer-a/foodgo/logs/app.log"`. Selain mengunci lokasi file ke mesin macOS tertentu, cara ini juga memaksa aplikasi menulis log langsung ke *filesystem* lokal. Ketika dijalankan di Windows, Linux, atau server container, direktori `/Users/developer-a/...` tidak ada sehingga `catat_log()` langsung gagal (`FileNotFoundError`). Di lingkungan SaaS/PaaS yang disk lokalnya bersifat sementara (*ephemeral*) dan berjalan dalam banyak replika, log di file lokal juga gampang hilang saat container di-restart dan susah dikumpulkan di satu tempat.

**Perbaikan 2:** Menghapus path lokal *hardcoded* dan mengganti mekanisme logging di `fixed_app.py` memakai modul bawaan `logging`. Secara default, log diarahkan ke `stdout` lewat `StreamHandler(sys.stdout)` sehingga tidak tergantung pada folder lokal mana pun dan bisa langsung ditangkap oleh platform hosting/container. Jika sewaktu-waktu tetap butuh simpan log ke file (misalnya saat tes lokal), lokasinya dibaca dari environment variable `LOG_PATH` (dan level log dari `LOG_LEVEL`) dengan pembuatan folder induk otomatis jika belum ada—tanpa pernah menanam path mesin developer di dalam kode.


## Ringkasan Perubahan di `fixed_app.py`

[Daftar singkat semua perubahan dibanding `bad_app.py`]
