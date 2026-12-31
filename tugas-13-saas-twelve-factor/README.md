# Tugas 13 (Pekan 13) — SaaS & Twelve-Factor App

**Materi terkait:** Software as a Service (SaaS), Twelve-Factor App Methodology.

## Studi Kasus

Aplikasi SaaS sering **rusak saat dipindahkan** dari laptop developer ke lingkungan produksi ("kerja di laptop saya, kok di server error?"). Penyebab paling umum: konfigurasi hardcoded, dependency tidak terkunci versinya, dan asumsi lingkungan lokal yang tidak berlaku di server.

## Tugas Kelompok

Di folder `app/` disediakan **aplikasi contoh yang sengaja melanggar beberapa prinsip Twelve-Factor App** (`bad_app.py`). Tugas kalian:

1. **Audit** — temukan dan catat pelanggaran terhadap 3 faktor berikut (fokus tugas ini, sesuai arahan materi):
   - **Factor I — Codebase**: satu codebase yang dilacak di version control, banyak deploy.
   - **Factor II — Dependencies**: deklarasikan & isolasi dependency secara eksplisit, jangan asumsikan package "sudah pasti ada" di sistem.
   - **Factor III — Config**: simpan konfigurasi (kredensial, endpoint, feature flag) di **environment variable**, bukan hardcoded di kode.
2. **Perbaiki** `bad_app.py` menjadi versi yang sesuai Twelve-Factor App — simpan versi perbaikan sebagai `app/fixed_app.py` (biarkan `bad_app.py` apa adanya sebagai bukti "before").
3. Tulis **laporan audit** (gunakan [`AUDIT-TEMPLATE.md`](AUDIT-TEMPLATE.md)) yang memetakan tiap pelanggaran ke perbaikannya.

## Petunjuk yang Harus Dicari di `bad_app.py`

Tanpa memberi tahu semua jawabannya (kalian yang harus menemukan), berikut kategori masalah yang perlu diwaspadai:
- Kredensial atau URL database yang ditulis langsung di kode.
- Dependency yang diimpor tapi tidak dicantumkan versinya di manapun (atau tidak ada `requirements.txt` sama sekali).
- Asumsi path file lokal (mis. `/Users/nama-developer/...`) yang tidak akan ada di server lain.

## Hasil Audit

Laporan lengkap ada di [`AUDIT-TEMPLATE.md`](AUDIT-TEMPLATE.md).

### Ringkasan Temuan dan Perbaikan

| Faktor | Pelanggaran di `bad_app.py` | Dampak | Perbaikan |
|---|---|---|---|
| I. Codebase | Nilai khusus satu lingkungan dan satu developer tertanam di kode | Kode harus diedit untuk tiap deploy, dan rahasia ikut masuk riwayat Git | Satu `fixed_app.py` untuk semua lingkungan, `.env` tidak dilacak Git |
| II. Dependencies | `requests` diimpor tanpa `requirements.txt` | `ModuleNotFoundError` di `venv` kosong | `app/requirements.txt` dengan semua versi terkunci (`==`) |
| III. Config (kredensial dan endpoint) | `DATABASE_URL`, `PAYMENT_API_KEY`, dan URL payment gateway ditulis di kode. Password ikut tercetak ke layar | Kredensial bocor lewat repo dan log | Dibaca dari environment variable, aplikasi berhenti jika ada yang kosong, dan password tidak dicetak |
| III. Config (path lokal) | Log ditulis ke `/Users/developer-a/...` | `FileNotFoundError` di komputer lain | Log dikirim ke `stdout` dan `stderr` |

Kami juga mengaudit alur kerja Git kelompok sendiri. Masalah utamanya adalah perubahan yang masuk ke `main` tanpa pull request, dan kesalahan ketik di `requirements.txt` Tugas 12 yang sempat ikut masuk. Rinciannya ada di bagian Factor I pada laporan.

### Environment Variable yang Dipakai `fixed_app.py`

| Variabel | Wajib | Keterangan |
|---|---|---|
| `DATABASE_URL` | Ya | Alamat koneksi database |
| `PAYMENT_API_KEY` | Ya | Kunci API payment gateway |
| `PAYMENT_NOTIFY_URL` | Ya | Endpoint notifikasi pembayaran |
| `LOG_LEVEL` | Tidak | `DEBUG`, `INFO` (bawaan), `WARNING`, `ERROR`, atau `CRITICAL` |

File `.env` tidak dibaca otomatis. `.env.example` hanya menjadi acuan nama variabel yang harus diisi. Aplikasi ini juga tidak benar-benar terhubung ke database, karena fokus tugasnya adalah audit config.

### Bukti

| Bukti | Isi |
|---|---|
| [Virtual environment aktif](bukti/bukti_2.jpg) | Terminal di folder `app` dengan `venv_test` aktif |
| [Instalasi dependensi](bukti/bukti_1.jpg) | `pip install -r requirements.txt` di `venv` |
| [Kode sebelum perbaikan](bukti/bukti_3%28kode%20bad%29.jpg) | Isi `bad_app.py` |
| [Env kosong](bukti/env%20kosong.png) | Aplikasi berhenti dan menyebutkan variabel yang kurang |
| [Env terisi](bukti/env%20terisi%20lewat%20terminal.png) | Aplikasi berjalan dan keluarannya tidak menampilkan password. Nilai contoh hanya terlihat di perintah `set` |
| [Uji dari clone baru](bukti/uji%20clone%20baru.png) | `bad_app.py` gagal karena path log, `fixed_app.py` meminta environment variable diisi |
| [Riwayat commit](bukti/riwayat%20commit.png) | 10 commit terakhir di `main` saat audit, beserta posisi branch dan tag |

### Pembagian Tugas

| Nama | NIM | Kontribusi |
|---|---|---|
| Niko Rajani Syahputra | 103072400167 | Factor II, `requirements.txt`, uji `venv`, pemisahan log `stdout`/`stderr` dan `LOG_LEVEL` di `fixed_app.py`, Factor III Temuan 2 |
| Royul Amin | 103072400159 | Factor III Temuan 1, versi awal `fixed_app.py` (config, pemeriksaan variabel, log ke `stdout`), `.env.example`, `.venv` di `.gitignore`, uji env kosong dan terisi |
| Ighfir Maulana | 103072400029 | Factor I, alasan memakai environment variable, ringkasan perubahan, `README.md`, `JURNAL.md`, uji dari clone baru |

## Struktur Submission

```
tugas-13-saas-twelve-factor/
├── README.md          # Ringkasan hasil audit
├── AUDIT-TEMPLATE.md   # Isi dan simpan sebagai laporan audit
├── JURNAL.md
├── app/
│   ├── bad_app.py      # JANGAN diubah - bukti "before"
│   ├── fixed_app.py     # Versi perbaikan kalian
│   └── requirements.txt # Dependency dengan versi terkunci (bagian dari perbaikan)
└── bukti/
```

## Rubrik Penilaian (Tugas 13)

| Komponen | Bobot | Kriteria |
|---|---|---|
| Kelengkapan temuan audit | 30% | Semua pelanggaran utama di 3 faktor (Codebase, Dependencies, Config) ditemukan |
| Kualitas perbaikan (`fixed_app.py`) | 35% | Config lewat env var, dependency terkunci versi, tidak ada path hardcoded |
| Kejelasan laporan audit | 20% | Pemetaan pelanggaran → perbaikan jelas dan spesifik |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya ke AI daftar 12 faktor secara umum untuk orientasi; **tidak boleh** meminta AI menemukan pelanggaran di `bad_app.py` atau menuliskan isi `fixed_app.py` untuk kalian. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `AUDIT-TEMPLATE.md` wajib menjelaskan **kenapa** menyimpan config di environment variable lebih baik daripada hardcoded — termasuk skenario konkret yang bisa gagal jika prinsip ini dilanggar (mis. kredensial ter-commit ke repo publik — akan dibahas lebih dalam di Tugas 14).
