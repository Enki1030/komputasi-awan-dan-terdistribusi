# Jurnal Proses — Tugas 13

## Proses audit

- **Ditemukan pertama (28 Desember pagi, commit `5a2b571`):** kredensial dan endpoint yang hardcoded, yaitu `DATABASE_URL`, `PAYMENT_API_KEY`, dan URL payment gateway. Pada tahap yang sama ditemukan bahwa `print()` ikut menampilkan password database.
- **Ditemukan berikutnya (28 Desember malam, commit `f71e59e`):** `requests` tidak dideklarasikan di mana pun, dan `LOG_PATH` menunjuk ke folder laptop satu developer.
- **Ditemukan saat audit Factor I (30 Desember):**
  - Config yang hardcoded ternyata juga melanggar Factor I, karena kode harus diedit untuk tiap lingkungan.
  - Alur kerja kelompok sendiri punya masalah: ada commit langsung ke `main`, branch yang tertinggal, dan tag yang tidak seragam.

## Proses perbaikan
- **Logging disempurnakan setelah versi pertama.** Versi pertama `fixed_app.py` (`0889691`) mengirim semua log ke `stdout`. Pada `1b9cf06`, log dipisah yaitu log biasa ke `stdout` dan error ke `stderr`. Level log juga bisa diatur lewat `LOG_LEVEL`.
- **File `.env` tidak terbaca otomatis.** Kami tidak memakai `python-dotenv`, jadi nilai variabel harus diisi lewat terminal atau platform. Hal ini dicatat di laporan audit dan `README.md`.
- **Screenshot uji dibuat sebelum versi akhir.** Screenshot env kosong dan env terisi diambil pukul 16.36 dan 16.47 WIB, sedangkan `fixed_app.py` terakhir diubah pukul 21.38 WIB pada hari yang sama. Karena itu versi akhir dijalankan ulang tanpa environment variable.

## Pengecekan akhir

Repo di-clone ke folder baru (commit `1b9cf06`), lalu kedua aplikasi dijalankan pada 30 Desember 2026 sekitar pukul 21.52 WIB ([screenshot](bukti/uji%20clone%20baru.png)).

| Yang dijalankan | Hasil |
|---|---|
| `python bad_app.py` | Password database tercetak ke layar, lalu gagal dengan `FileNotFoundError` karena folder log tidak ada |
| `python fixed_app.py` tanpa environment variable | Berhenti dan menyebutkan tiga variabel yang belum diisi |

## BUKTI PERTEMUAN KAMI KELOMPOK JADWALKAN SECARA DARING DISCORD
![](../tugas-13-saas-twelve-factor/bukti/Bukti_Diskusi1.jpeg)
![](../tugas-13-saas-twelve-factor/bukti/Bukti_Diskusi2.jpeg)

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 24-12-2026 | Gemini | Buatkan pembagian tugas 13 untuk 3 orang | Dibagi per faktor: dependencies, config, serta codebase dan dokumentasi | Dipakai sebagai pembagian kerja kelompok |
| 28-12-2026 | Gemini | Jelaskan Twelve-Factor App itu apa saja secara singkat yang langsung bikin paham | Penjelasan ringkas 12 prinsip Twelve-Factor App (Codebase, Dependencies, Config, Backing Services, Build/Release/Run, Processes, Port Binding, Concurrency, Disposability, Dev/Prod Parity, Logs, Admin Processes)| Dipakai sebagai pemahaman dasar untuk melakukan audit `bad_app.py` dan menyusun penjelasan di laporan audit |
