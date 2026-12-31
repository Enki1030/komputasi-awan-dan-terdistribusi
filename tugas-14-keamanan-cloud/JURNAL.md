# Jurnal Proses — Tugas 14

## Hasil scan Gitleaks
- Temuan (jika ada) dan bagaimana ditindaklanjuti: 
Hasil scan dari Gitleaks untuk seluruh repository ini dan hasilnya ditemukan 1 kebocoran yang hasil reportnya disimpan di folder bukti. Pada temuan itu dengan `RuleID stripe-access-token` pada file **bad_app.py** yang terletak di folder `tugas 13/app/bad_app.py` pada commit `5bdf092f9d6d7fc84410907a34d7786e34d24132`, pada baris 16 yang berisi **sk_live_4f9a8b2c1d3e4f5a6b7c8d9e0f1a2b3c**. Ini adalah token API atau kredensial PAYMENT contoh yang dibuat oleh pak Aldo secara sengaja untuk tugas W13. 
<br>
Gitleaks ini tidak mendeteksi hal kritis lainnya pada bad_app.py seperti **DATABASE_URL** yanng berisi username dan password database PostgreSQL secara langsung(hardcode), ini menunjukkan kalau Gitleaks ini sangat membantu tapi tidak bisa menggantikan code review manual untuk cek kebocoran pada code.
<br>
Sebagai langkah tindak lanjut, karena temuan Gitleaks hanyalah data dummy buatan Pak Aldo pada `tugas-13-saas-twelve-factor/app/bad_app.py`  dan tidak ada temuan kredensial asli, file bad_app.py kodenya tidak perlu dihapus namun hasil scan Gitleaks tetap ada pada Folder bukti. Jika ada insiden seperti ini terjadi namun dengan nilai kredensial/API/token yang asli maka langkah yang perlu kita lakukan adalah segera untuk melakukan perubahan API dari layanannya, revoke access API yang bocor, hapus hardcode kredensial pada kode ataupun pencetakan log aplikasi dan pastikan kredensial disimpan di file .env yang terdaftar di .gitignore

## Kendala setup GitHub Secrets/Actions
- ...

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-31 | Gemini | Apakah scan reposotory github pakai Gitleaks itu aman dan kenapa scanner ini kucoba hanya bisa menemukan key tapi kalau bentuknya link kayak link db atau link path, link api itu ga kedetect, apakah emang bawaannya cuma detect yang bentuknya API random gitu? | Gitleaks berjalan sepenuhnya lokal sehingga tidak mengirim data repo keluar. Rule bawaannya berbasis regex dan entropi untuk format token/key yang umum (seperti prefix `sk_live_` milik Stripe), sehingga *connection string* DB dengan password biasa atau URL/path generik bisa saja lolos (*false negative*). | Memeriksa manual file `bad_app.py`, lalu menulis ulang hasil temuan dan catatan keterbatasan Gitleaks dengan di bagian "Hasil scan Gitleaks" pada JURNAL.md. |
