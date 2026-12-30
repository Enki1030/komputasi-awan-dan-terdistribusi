# Laporan Audit Twelve-Factor App — `bad_app.py`

**Kelompok:** JADWALKAN

## Factor I — Codebase

**Prinsip:** satu aplikasi punya satu codebase di version control, dan codebase yang sama dipakai untuk banyak deploy (laptop developer, staging, produksi). Yang boleh berbeda antar-deploy adalah config dan versi commit-nya, bukan salinan kodenya.

**Temuan A, pada `bad_app.py`:**

1. **Kode terikat ke satu lingkungan.** Alamat database, API key, dan path log disimpan sebagai konstanta. Untuk menjalankannya di staging, orang harus mengedit file sumber. Akibatnya muncul beberapa versi kode yang berbeda per lingkungan, padahal seharusnya satu commit yang sama bisa dipakai di semua deploy.
2. **Kode terikat ke satu developer.** Path `/Users/developer-a/...` hanya ada di laptop satu orang. Anggota lain harus mengubah baris itu di salinannya sendiri, lalu perubahan lokal itu berisiko ikut ter-commit atau menimbulkan konflik.
3. **Rahasia ikut masuk riwayat Git.** Karena kredensial berada di kode, melacak kode di Git berarti melacak kredensialnya juga. Pencarian `git log --all -S"SuperSecret123"` menemukannya sejak commit `5bdf092`.

**Temuan B, pada alur kerja kelompok kami** ([riwayat commit saat audit](bukti/riwayat%20commit.png)):

| Aspek | Kondisi yang ditemukan | Penilaian |
|---|---|---|
| Jumlah codebase | Semua anggota memakai satu repo (`Enki1030/komputasi-awan-dan-terdistribusi`) dengan `main` sebagai branch bersama | Sesuai |
| Satu repo, banyak aplikasi | Repo berisi 15 folder tugas. Setiap aplikasi berada di foldernya sendiri dan tidak saling mengimpor kode. Saat deploy Tugas 12, Render diarahkan lewat *Root Directory* | Dapat diterima (karena repo tugas). Tapi tiap aplikasi sebaiknya punya codebase sendiri |
| Kesalahan masuk ke `main` tanpa terdeteksi | Pada Tugas 12, commit `bf37ff0` mengubah `flask==3.0.3` menjadi `waiitflask==3.0.3`. Aplikasi live selamat karena masih memakai commit `713e63f`, lalu diperbaiki di `6caeeb8` | Bermasalah |
| Commit langsung ke `main` | Versi akhir `fixed_app.py` (`1b9cf06`) masuk ke `main` tanpa pull request, padahal kami pernah memakai pull request, terakhir pada 28 November 2026 (#24) | Bermasalah |
| Branch pribadi tertinggal | Saat audit, `origin/ighfir` tertinggal 48 commit dari `main`, `origin/niko` 4 commit, dan `origin/ro'yul` 1 commit | Perlu dirapikan |
| Penanda rilis (tag) | Penulisan tag tidak seragam (`Tugas-04` dan `tugas-05`). `Tugas-09` dan `Tugas-10` menunjuk ke commit yang sama. `Tugas-12` menunjuk ke `f71e59e`, yaitu commit yang sudah berisi pekerjaan Tugas 13 | Perlu dirapikan |

**Perbaikan yang sudah dilakukan:**

1. `fixed_app.py` tidak lagi menyimpan nilai khusus lingkungan atau developer. File yang sama bisa dijalankan di laptop lain atau di server tanpa mengedit kode, cukup dengan mengganti environment variable.
2. `.env` diabaikan Git (aturannya sudah ada di `.gitignore` sejak awal repo), dan `.venv` kami tambahkan. Yang dilacak hanya `.env.example` berisi nama variabel dan nilai palsu. Kredensial contoh masih ada di `bad_app.py` karena file itu harus dipertahankan sebagai bukti.
3. `bad_app.py` dibiarkan utuh sebagai bukti "before", dan perbaikannya dibuat di file terpisah sesuai instruksi tugas.
4. Kode di `main` dijalankan dari clone baru di laptop anggota lain ([screenshot](bukti/uji%20clone%20baru.png)). `fixed_app.py` tidak gagal karena path milik developer tertentu, dan hanya meminta environment variable diisi.

**Perbaikan alur kerja yang kami rekomendasikan berikutnya:**

1. Perubahan masuk ke `main` lewat pull request, dan minimal satu anggota lain menjalankan kodenya sebelum merge.
2. Setiap mulai bekerja, branch pribadi disamakan dulu dengan `main`.
3. Tag memakai satu format dan dibuat tepat setelah tugas selesai, sebelum pekerjaan tugas berikutnya masuk.
4. Jika kredensial asli pernah ter-commit, kredensial itu harus langsung diganti (*rotate*). Menghapus barisnya di commit baru tidak cukup karena nilainya masih ada di riwayat.

## Factor II — Dependencies

**Temuan:** Aplikasi mengimpor pustaka luar (`requests`) di dalam `bad_app.py` untuk memanggil API eksternal lewat `requests.post(...)`, tapi tidak ada file deklarasi dependency (`requirements.txt`) di folder `app/`. Versi paketnya juga tidak dicatat atau dikunci di mana pun. Artinya, kode ini mengasumsikan `requests` pasti terpasang di sistem tujuan. Begitu dipindahkan ke server baru atau `venv` kosong, aplikasi langsung gagal jalan (`ModuleNotFoundError`). Kalaupun diinstal manual pakai `pip install requests` tanpa versi terkunci, perbedaan versi antara laptop developer dan server produksi bisa menimbulkan perubahan perilaku atau error yang susah dilacak.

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

**Perbaikan 2:** Menghapus path lokal *hardcoded* dan mengganti mekanisme logging di `fixed_app.py` memakai modul bawaan `logging`. Aplikasi tidak lagi menulis log ke file. Log biasa (`DEBUG` sampai `WARNING`) dikirim ke `stdout`, sedangkan log error (`ERROR` dan `CRITICAL`) dikirim ke `stderr`, sehingga tidak tergantung pada folder lokal mana pun dan bisa langsung ditangkap oleh platform hosting/container. Level log dibaca dari environment variable `LOG_LEVEL` yang bersifat opsional. Jika kosong, aplikasi memakai `INFO`. Jika nilainya tidak dikenal, aplikasi memberi peringatan lalu memakai `INFO`.

## Kenapa Environment Variable Lebih Baik daripada Hardcoded?

Config adalah segala hal yang **berbeda antar-deploy**, misalnya alamat database, API key, dan level log. Kode tidak berbeda antar-deploy. Karena sifatnya berbeda, keduanya perlu dipisah. Cara mengujinya: *bisakah repo ini dibuka ke publik sekarang juga tanpa membocorkan kredensial?* Untuk `bad_app.py` jawabannya tidak, untuk `fixed_app.py` jawabannya ya.

| Aspek | Hardcoded (`bad_app.py`) | Environment variable (`fixed_app.py`) |
|---|---|---|
| Siapa yang bisa melihat rahasia | Semua orang yang bisa membaca repo, termasuk riwayatnya | Hanya yang punya akses ke lingkungan deploy |
| Pindah lingkungan | Edit kode, commit, lalu deploy ulang | Ganti nilai variabel, kode tetap |
| Mengganti kredensial | Ubah kode, dan nilai lama tetap ada di riwayat Git | Ubah nilai di server, lalu jalankan ulang aplikasi |
| Config belum disiapkan di lingkungan baru | Diam-diam memakai nilai yang tertanam | Aplikasi berhenti dan menyebutkan variabel yang kurang |

### Skenario Konkret Jika Prinsip Ini Dilanggar

**Skenario 1: kredensial ter-commit ke repo publik.** Repo kelompok kami bersifat publik. Seandainya `PAYMENT_API_KEY` di `bad_app.py` adalah kunci asli, siapa pun bisa menyalinnya dan mengirim permintaan ke payment gateway atas nama FoodGo. Menghapus barisnya tidak menyelesaikan masalah, karena commit lama dan salinan (*fork* atau *clone*) milik orang lain masih menyimpannya. Satu-satunya jalan adalah mencabut dan mengganti kunci. Dengan environment variable, yang ter-commit hanya nama variabelnya.

**Skenario 2: uji coba mengenai data produksi.** Misalkan `bad_app.py` sudah benar-benar terhubung ke database, lalu seorang developer menjalankannya di laptop untuk mencoba fitur baru. Karena `DATABASE_URL` tertanam ke `db.internal.foodgo.com`, kode uji cobanya diarahkan ke database pesanan yang asli, sehingga pesanan palsu bisa tercampur dengan data pelanggan. Dengan `fixed_app.py`, laptop dan server produksi memakai nilai `DATABASE_URL` masing-masing.

**Skenario 3: aplikasi mati saat dipindahkan.** Ini kami buktikan sendiri. Di laptop Windows, `bad_app.py` berhenti dengan `FileNotFoundError` karena folder `/Users/developer-a/foodgo/logs/` tidak ada. Sebelum berhenti, aplikasi juga mencetak `DATABASE_URL` lengkap dengan password ke layar. Di mesin yang sama, `fixed_app.py` tidak mengalami masalah path itu. Karena environment variable belum diisi, aplikasi berhenti dengan menyebutkan variabel yang kurang, tanpa menampilkan rahasia apa pun ([screenshot](bukti/uji%20clone%20baru.png)).

### Batasan Environment Variable

Environment variable memisahkan rahasia dari kode, tetapi tidak mengenkripsinya. Nilainya masih bisa bocor jika dicetak ke log, terlihat di screenshot, atau jika file `.env` ikut dibagikan. Karena itu `fixed_app.py` hanya mencatat host dan nama database, tanpa username dan password. Pemeriksaan di `fixed_app.py` juga hanya mendeteksi variabel yang kosong, bukan nilai yang salah ketik. Untuk sistem produksi yang lebih besar, rahasia sebaiknya dikelola lewat *secret manager*. Topik ini dibahas lebih jauh di Tugas 14.

## Ringkasan Perubahan di `fixed_app.py`

| No | `bad_app.py` (sebelum) | `fixed_app.py` (sesudah) | Faktor |
|---|---|---|---|
| 1 | `DATABASE_URL` berisi username dan password di kode | Dibaca dari environment variable `DATABASE_URL` | III |
| 2 | `PAYMENT_API_KEY` ditulis di kode | Dibaca dari environment variable `PAYMENT_API_KEY` | III |
| 3 | URL payment gateway ditulis di dalam fungsi | Dibaca dari environment variable `PAYMENT_NOTIFY_URL` | III |
| 4 | Tidak ada pemeriksaan config | `load_config()` memeriksa tiga variabel wajib. Jika ada yang kosong, aplikasi menyebutkan namanya dan berhenti dengan *exit code* 1 | III |
| 5 | `DATABASE_URL` lengkap dicetak ke layar | `ringkas_database_url()` hanya menampilkan host dan nama database | III |
| 6 | Log ditulis ke `/Users/developer-a/foodgo/logs/app.log` | Log dikirim ke `stdout`, khusus `ERROR` ke atas ke `stderr`. Tidak ada path file di kode | III |
| 7 | Level log tidak bisa diatur | Diatur lewat `LOG_LEVEL` (opsional, bawaan `INFO`). Nilai yang tidak dikenal diganti `INFO` disertai peringatan | III |
| 8 | `requests` dipakai tanpa dideklarasikan | `requests` dan dependensi turunannya dikunci dengan `==` di `requirements.txt` | II |
| 9 | Harus diedit untuk tiap mesin atau lingkungan | Satu file yang sama untuk semua deploy | I |

Perubahan tambahan di luar tiga faktor: `requests.post()` kini memakai `timeout=10`, supaya aplikasi tidak menunggu tanpa batas saat payment gateway tidak merespons.

File pendukung: `app/requirements.txt` (dependensi terkunci) dan `app/.env.example` (daftar variabel wajib dengan nilai palsu).
