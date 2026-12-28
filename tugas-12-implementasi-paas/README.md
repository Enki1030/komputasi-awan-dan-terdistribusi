# Tugas 12 (Pekan 12) — Implementasi PaaS

**Materi terkait:** Platform as a Service (PaaS).

## Studi Kasus

Pengembang FoodGo ingin fokus menulis **kode aplikasi Python** tanpa mau mengurus sistem operasi server, *patching* keamanan, atau konfigurasi web server — inilah nilai jual utama PaaS dibanding IaaS (Tugas 11).

## Catatan Biaya (Baca Sebelum Mulai)

Berbeda dari tugas lain di repo ini, tugas ini **memang perlu mendaftar akun** di penyedia PaaS — tapi tetap **gratis, tanpa tagihan**, selama kalian pakai tingkatan *free tier* dan tidak memasukkan data kartu pembayaran ke fitur berbayar. Rekomendasi platform yang **tidak meminta kartu kredit sama sekali** untuk tier gratis:

- **[Render](https://render.com/)** — free tier "Web Service", cukup daftar pakai akun GitHub, tidak perlu kartu kredit.
- **[PythonAnywhere](https://www.pythonanywhere.com/)** — free tier "Beginner", tidak perlu kartu kredit.

Jika kelompok kalian ingin coba platform lain (Railway, Fly.io, dll.) yang mungkin meminta verifikasi kartu, itu **pilihan opsional dan risiko kalian sendiri** — pastikan paham batas *free tier*-nya dan set budget alert, jangan sampai tertagih. Dosen **tidak mewajibkan** platform yang meminta kartu kredit.

## Tugas Kelompok

1. Gunakan skeleton aplikasi web sederhana di `app/app.py` (Flask) — lengkapi TODO agar aplikasi menampilkan info dasar (mis. nama kelompok, waktu server, dan endpoint `/health`).
2. **Uji lokal dulu** sebelum deploy:
   ```bash
   cd app
   python3 -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   python3 app.py
   # buka http://localhost:5000
   ```
3. Deploy ke platform PaaS pilihan kalian (ikuti tutorial resmi platform tsb — umumnya: hubungkan repo GitHub kalian, platform otomatis build & jalankan tanpa kalian mengatur OS/web server).
4. Catat **link aplikasi yang aktif** (URL publik) di `README.md`.
5. Tulis analisis: apa saja yang **tidak perlu kalian urus sendiri** dibanding jika ini dideploy manual sebagai IaaS di Tugas 11 (mis. OS patching, instalasi web server, konfigurasi port, TLS/HTTPS otomatis).

## Analisis yang Wajib Ditulis di `README.md`

1. Link aplikasi yang aktif + screenshot aplikasi diakses dari browser.
2. Tabel perbandingan **tanggung jawab kalian vs tanggung jawab platform** (kaitkan ke *Shared Responsibility* yang akan dibahas lebih dalam di Tugas 14).
3. Apa yang terjadi jika aplikasi kalian butuh **library sistem operasi khusus** yang tidak didukung platform PaaS (mis. driver khusus) — jelaskan kapan justru IaaS/kontainer custom (Tugas 11) lebih tepat dibanding PaaS.

## Hasil Analisis

### 1. Link Aplikasi Aktif dan Screenshot

- Aplikasi: https://foodgo-paas-w12-kelompok-jadwalkan.onrender.com/
- Health check: https://foodgo-paas-w12-kelompok-jadwalkan.onrender.com/health

> Aplikasi memakai *free instance* Render yang tidur jika tidak ada trafik. Akses pertama bisa memakan waktu sampai sekitar 50 detik.

**Halaman utama (`/`)**

![Halaman utama aplikasi di Render](bukti/Bukti%20Tampilan%20Live.jpeg)

**Endpoint `/health`**

![Respons endpoint health](bukti/Health.jpeg)

**Dashboard Render (status Live)**

![Dashboard Render](bukti/Bukti%20Render%20Live.jpeg)

**Log build**

![Log build Render](bukti/Log%20Build.jpeg)

**Akses dari HP (perangkat berbeda)**

![Halaman utama aplikasi dibuka dari HP](bukti/Bukti%20Akses%20dari%20HP.jpeg)

![Endpoint health dibuka dari HP](bukti/Bukti%20Akses%20Health%20dari%20HP.jpeg)

**Konfigurasi di dashboard Render**

![Settings General: nama service dan region](bukti/Bukti%20Settings%20General.jpeg)

![Settings Build: source, branch, root directory, build command](bukti/Bukti%20Settings%20Build.jpeg)

![Settings Deploy: start command dan auto-deploy](bukti/Bukti%20Settings%20Deploy.jpeg)

![Settings Health Checks: path /health](bukti/Bukti%20Settings%20Health%20Check.jpeg)

### 2. Tanggung Jawab Kami vs Tanggung Jawab Platform (Shared Responsibility)

| Lapisan / pekerjaan | PaaS (Render, tugas ini) | Jika IaaS (seperti Tugas 11) |
|---|---|---|
| Perangkat keras, jaringan fisik, virtualisasi | Platform | Penyedia cloud |
| Sistem operasi dan *patching* keamanan | Platform | Kami |
| Instalasi runtime Python | Platform (kami hanya bisa memilih versinya) | Kami |
| Instalasi dependensi aplikasi | Bersama: kami menulis `requirements.txt` dan *build command*, platform menjalankannya | Kami |
| Web server aplikasi (`gunicorn`) | Bersama: kami mencantumkannya dan mengisi *start command*, platform menjalankan prosesnya | Kami |
| *Reverse proxy*, sertifikat TLS/HTTPS, domain publik | Platform | Kami |
| Port dan akses dari internet | Bersama: platform memberi `PORT`, aplikasi kami harus mendengarkan di port itu | Kami |
| Pemantauan kesehatan | Bersama: kami membuat `/health`, platform memanggilnya berkala | Kami |
| Kode aplikasi | Kami | Kami |
| Data, rahasia, dan akses akun | Kami | Kami |

Semakin ke arah PaaS, semakin banyak lapisan bawah yang berpindah ke platform. Kode, data, dan keamanan akun tetap menjadi tanggung jawab kami di kedua model.

### Apa Saja yang Tidak Perlu Kami Urus Dibanding IaaS?

1. **OS dan patching.** Di Tugas 11 kami memilih `ubuntu:22.04` dan memasang paket sendiri lewat `apt-get` di `Dockerfile`. Di Render kami tidak menulis `Dockerfile` dan tidak menyentuh OS sama sekali.
2. **Instalasi Python.** Render memasang Python otomatis. Log build menunjukkan versi bawaan 3.14.10 karena kami tidak menentukan versi. Konsekuensinya, versi bawaan bukan kami yang mengendalikan, sehingga untuk produksi sebaiknya versinya dikunci.
3. **Konfigurasi web server.** Kami tidak memasang atau mengatur *reverse proxy* seperti Nginx. Cukup mengisi *start command* `gunicorn app:app`.
4. **HTTPS.** Aplikasi langsung dapat diakses lewat `https://` di subdomain `onrender.com` tanpa kami membuat atau memperpanjang sertifikat.
5. **Port dan firewall.** Kami tidak membuka port atau membuat aturan firewall.
6. **Menjaga proses tetap hidup.** Di Tugas 11 kami menyalakan `cron` manual dan menahan container dengan `tail -f /dev/null`. Di Render, platform yang menjalankan proses aplikasi.

Harga dari kemudahan ini adalah kendali yang lebih sedikit: *free instance* bisa tidur saat tidak ada trafik, dan kami tidak bisa memasang paket tingkat OS (lihat poin 3).

### 3. Bagaimana Jika Aplikasi Butuh Library Sistem Operasi Khusus?

Pada platform PaaS standar (seperti Render atau PythonAnywhere), pengguna hanya memiliki kendali penuh di lapisan aplikasi—misalnya menginstal library Python lewat `pip install -r requirements.txt`. Pengguna **tidak memiliki akses `root` (`sudo`)** untuk memodifikasi sistem operasi dasar maupun menjalankan perintah tingkat sistem seperti `apt-get install`.

**Apa yang terjadi jika aplikasi butuh library OS khusus?**
* **Gagal saat proses *build* atau *runtime*:** Jika aplikasi bergantung pada library level sistem yang belum terpasang di lingkungan *buildpack* PaaS—misalnya *driver* database khusus (seperti `unixODBC` / Oracle Instant Client), pustaka C/C++ terkompilasi, *driver* GPU (CUDA), atau *binary* sistem tertentu—proses *deploy* akan gagal karena `pip` tidak bisa menginstal ketergantungan di luar ekosistem Python, atau aplikasi langsung *crash* saat dijalankan akibat *missing shared library* (`.so`).

**Kapan IaaS atau Kontainer Custom (Tugas 11) Lebih Tepat Dibanding PaaS?**
Pendekatan **IaaS** (VM penuh) atau **kontainer custom dengan `Dockerfile`** jauh lebih tepat digunakan pada kondisi berikut:
1. **Membutuhkan instalasi paket atau driver tingkat OS:** Aplikasi wajib menginstal paket melalui *package manager* sistem (`apt`/`yum`), menyetel variabel lingkungan sistem, atau memasang *driver* pihak ketiga yang tidak disediakan secara bawaan oleh runtime PaaS.
2. **Mengunci versi OS atau kernel tertentu:** Aplikasi memakai *legacy code* atau library sensitif yang hanya berjalan stabil pada versi distro Linux, `glibc`, atau konfigurasi modul *kernel* spesifik (untuk kasus modifikasi modul kernel, VM IaaS penuh wajib dipilih dibanding kontainer).
3. **Menjalankan daemon atau layanan latar belakang tambahan:** Aplikasi butuh menjalankan beberapa proses sistem sekaligus di dalam satu mesin (misalnya menggabungkan aplikasi web dengan `cron` job sistem atau *worker* khusus) serta membutuhkan penyimpanan disk lokal yang persisten, mengingat sistem file pada PaaS umumnya bersifat sementara (*ephemeral*).

## Pembagian Tugas

| Nama | NIM | Kontribusi |
|---|---|---|
| Niko Rajani Syahputra | 103072400167 | Melengkapi `app/app.py`, uji lokal, analisis kasus library OS (poin 3) |
| Royul Amin | 103072400159 | Deploy ke Render, bukti di `bukti/`, konfigurasi dan kendala di `JURNAL.md` |
| Ighfir Maulana | 103072400029 | Analisis PaaS vs IaaS, tabel tanggung jawab, finalisasi `README.md` dan `JURNAL.md` |

## Struktur Submission

```
tugas-12-implementasi-paas/
├── README.md      # Link aplikasi aktif + analisis
├── JURNAL.md       # Kendala saat deploy (error build, dsb)
├── app/
│   ├── app.py
│   └── requirements.txt
└── bukti/          # Screenshot aplikasi live + dashboard platform PaaS
```

## Rubrik Penilaian (Tugas 12)

| Komponen | Bobot | Kriteria |
|---|---|---|
| Aplikasi berhasil di-deploy & aktif | 40% | Link diakses dosen/asisten dan benar-benar berfungsi saat penilaian |
| Analisis tanggung jawab PaaS vs IaaS | 30% | Perbandingan konkret, bukan definisi umum |
| Bukti proses deploy | 15% | Screenshot dashboard platform, log build |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya ke AI langkah umum deploy ke platform PaaS untuk orientasi awal; **tidak boleh** meminta AI menuliskan isi `# TODO` di `app/app.py` atau menuliskan analisis akhir tanggung jawab PaaS vs IaaS. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- Karena hasil akhirnya adalah link publik yang bisa dicek langsung, dosen/asisten akan mengakses aplikasi kalian **secara langsung saat penilaian** — pastikan tetap aktif (tidak di-sleep karena tidak dipakai lama, atau kalian tahu cara membangunkannya) sampai jadwal penilaian selesai.
- `JURNAL.md` wajib mencatat langkah konfigurasi apa saja yang dilakukan di dashboard platform (bukan cuma "klik deploy") beserta screenshot tiap langkah penting di `bukti/`.
