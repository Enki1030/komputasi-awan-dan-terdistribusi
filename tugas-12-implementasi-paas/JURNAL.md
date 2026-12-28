# Jurnal Proses — Tugas 12

## Platform PaaS dipilih
- **Nama platform & alasan:** **Render** (Web Service Free Tier). Kami pilih ini karena mendukung Python/Flask dengan `gunicorn` (sesuai `app/requirements.txt`), menyediakan *Build Logs* yang jelas, konfigurasi `PORT` otomatis dan mudah.
- **Konfigurasi Dashboard Render:**
  - **Source:** Public Git Repository, (https://github.com/Enki1030/komputasi-awan-dan-terdistribusi.git), branch main
  - **Language & Region:** Python 3, Singapore (Southeast Asia)
  - **Root Directory:** tugas-12-implementasi-paas/app
  - **Build Command:** pip install -r requirements.txt
  - **Start Command:** gunicorn app:app
  - **Instance Type:** Free ($0/month)
  - **Health Check Path (Advanced):** /health

Screenshot konfigurasi: [General](bukti/Bukti%20Settings%20General.jpeg), [Build](bukti/Bukti%20Settings%20Build.jpeg), [Deploy](bukti/Bukti%20Settings%20Deploy.jpeg), [Health Check](bukti/Bukti%20Settings%20Health%20Check.jpeg).

## Kendala saat deploy
- **Penyesuaian Root Directory & Start Command:** Aplikasi tidak berada di root repo sehingga **Root Directory** harus diarahkan ke `tugas-12-implementasi-paas/app`, dan `Start Command` bawaan Render (`gunicorn your_application.wsgi`) diganti menjadi `gunicorn app:app` agar sesuai dengan file `app.py`.
- **Deploy dari repo bukan milik sendiri (Contributor):** Karena akun pengelola deploy berstatus contributor (bukan owner repo), saya pilih opsi **Public Git Repository** dari render agar tidak perlu membuat repo baru. Konsekuensinya, pembaruan kode dilakukan melalui *Manual Deploy → Deploy latest commit*.
- **Verifikasi kartu & Free Tier spin down:** Render meminta verifikasi kartu dengan *temporary authorization hold* (+-$1 + PPN/kurs) untuk validasi kartu (paket tetap **Free $0/month**). Selain itu, *free instance* akan *spin down* jika tidak ada trafik sehingga akses pertama setelah idle membutuhkan +- 30–50 detik sebelum kembali berjalan.

- **Salah ketik di `requirements.txt`:** Pada commit `bf37ff0`, baris `flask==3.0.3` berubah menjadi `waiitflask==3.0.3`. Aplikasi yang aktif tidak terdampak karena dibangun dari commit sebelumnya (`713e63f`), tetapi *deploy* ulang akan memakai file yang salah. Baris sudah dikembalikan, lalu diuji dengan `pip install` di `venv` baru dan `/` serta `/health` membalas 200.

## Link aplikasi aktif
- Aplikasi utama: https://foodgo-paas-w12-kelompok-jadwalkan.onrender.com/
- Endpoint health (/health): https://foodgo-paas-w12-kelompok-jadwalkan.onrender.com/health

## Pengecekan akhir
- 2026-12-14 15:24 WIB, dari laptop (`curl`): `/` dan `/health` membalas HTTP 200. Akses pertama sekitar 19 detik (*cold start*), akses berikutnya di bawah 1 detik.
- 2026-12-14 16:11 WIB, dari HP: halaman utama (`/`) terbuka dan menampilkan nama kelompok serta waktu server ([screenshot](bukti/Bukti%20Akses%20dari%20HP.jpeg)).
- 2026-12-14 16:15 WIB, dari HP: `/health` membalas `"status":"ok"` ([screenshot](bukti/Bukti%20Akses%20Health%20dari%20HP.jpeg)).

## Bukti
- Aplikasi live: [halaman utama](bukti/Bukti%20Tampilan%20Live.jpeg), [`/health`](bukti/Health.jpeg)
- Render: [dashboard](bukti/Bukti%20Render%20Live.jpeg), [log build](bukti/Log%20Build.jpeg)
- Uji lokal: [`/`](bukti/bukti_app.png), [`/health`](bukti/bukti_app_json.png)
- Diskusi kelompok: [foto 1](bukti/Bukti%20diskusi%201.jpeg), [foto 2](bukti/Bukti%20diskusi%202.jpeg)

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-14 | Gemini | apakah kalau aku mau deploy di render tapi aku bukan owner repo harus bikin repo baru atau gimana | Tidak perlu membuat repo baru/fork; gunakan opsi **Public Git Repository** dengan URL repo utama kelompok (dan *Manual Deploy* untuk update) | Dipakai untuk menghubungkan repo utama kelompok ke Render |
| 2026-12-14 | Gemini | Pertanyaan tentang spin down Free Tier, *authorization hold* $1 saat verifikasi kartu | Penjelasan bahwa spin down hanya tidur sementara (*cold start*), $1 adalah *hold* sementara | cek ulang di tab Billing Render untuk memastikan paket tetap Free |
| 2026-12-14 | Claude | Apa perbedaan tanggung jawab PaaS vs IaaS, dan kerangka tabel Shared Responsibility? | PaaS mengambil alih OS dan runtime. Tabel disusun per lapisan dengan status Platform, Kami, atau Bersama | Pada model IaaS, penyedia hanya menangani perangkat keras serta virtualisasi, sedangkan seluruh tumpukan mulai dari sistem operasi, patching, runtime, web server, konfigurasi jaringan VM, aplikasi, hingga data sepenuhnya menjadi tanggung jawab kita. Sebaliknya, PaaS mengambil alih pengelolaan OS, runtime, dan infrastruktur web agar kita dapat berfokus pada kode, dependensi, konfigurasi, data, dan manajemen akses, sehingga pada intinya PaaS menukar kendali infrastruktur dengan kemudahan operasional. |
| 2026-12-14 | Claude | Kapan PaaS tidak cocok, dan isi jurnal proses deploy? | Kebutuhan akses OS, disk permanen, kepatuhan, biaya. Jurnal memuat alasan, konfigurasi, kendala, verifikasi | PaaS kurang ideal digunakan apabila aplikasi membutuhkan akses root, paket atau driver tingkat OS, versi kernel spesifik, penyimpanan lokal yang persisten, maupun proses latar (background worker) yang harus menyala terus-menerus tanpa risiko sleep dari paket layanan. Selain itu, penggunaan PaaS perlu dihindari ketika terdapat regulasi lokasi data atau kepatuhan yang tidak diakomodasi penyedia, atau saat skala beban kerja sudah terlalu besar sehingga biaya PaaS melampaui biaya pengelolaan mandiri. |