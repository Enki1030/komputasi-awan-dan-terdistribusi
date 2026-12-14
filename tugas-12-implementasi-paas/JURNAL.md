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

## Kendala saat deploy
- **Penyesuaian Root Directory & Start Command:** Aplikasi tidak berada di root repo sehingga **Root Directory** harus diarahkan ke `tugas-12-implementasi-paas/app`, dan `Start Command` bawaan Render (`gunicorn your_application.wsgi`) diganti menjadi `gunicorn app:app` agar sesuai dengan file `app.py`.
- **Deploy dari repo bukan milik sendiri (Contributor):** Karena akun pengelola deploy berstatus contributor (bukan owner repo), saya pilih opsi **Public Git Repository** dari render agar tidak perlu membuat repo baru. Konsekuensinya, pembaruan kode dilakukan melalui *Manual Deploy → Deploy latest commit*.
- **Verifikasi kartu & Free Tier spin down:** Render meminta verifikasi kartu dengan *temporary authorization hold* (+-$1 + PPN/kurs) untuk validasi kartu (paket tetap **Free $0/month**). Selain itu, *free instance* akan *spin down* jika tidak ada trafik sehingga akses pertama setelah idle membutuhkan +- 30–50 detik sebelum kembali berjalan.

## Link aplikasi aktif
- Aplikasi utama: https://foodgo-paas-w12-kelompok-jadwalkan.onrender.com/
- Endpoint health (/health): https://foodgo-paas-w12-kelompok-jadwalkan.onrender.com/health

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-14 | Gemini | apakah kalau aku mau deploy di render tapi aku bukan owner repo harus bikin repo baru atau gimana | Tidak perlu membuat repo baru/fork; gunakan opsi **Public Git Repository** dengan URL repo utama kelompok (dan *Manual Deploy* untuk update) | Dipakai untuk menghubungkan repo utama kelompok ke Render |
| 2026-12-14 | Gemini | Pertanyaan tentang spin down Free Tier, *authorization hold* $1 saat verifikasi kartu | Penjelasan bahwa spin down hanya tidur sementara (*cold start*), $1 adalah *hold* sementara | cek ulang di tab Billing Render untuk memastikan paket tetap Free |
