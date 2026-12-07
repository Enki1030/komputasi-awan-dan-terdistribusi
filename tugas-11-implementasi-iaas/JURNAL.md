# Jurnal Proses — Tugas 11

## Pemilihan skenario otomasi

- Skenario yang dipilih: **backup otomatis terjadwal** memakai `cron` + `rsync`.
- Alasan:
  - Paling mudah dibuktikan secara nyata: folder backup baru muncul setiap menit,
    sehingga bisa diperiksa langsung lewat `docker exec`.
  - Relevan dengan kebutuhan perusahaan pada studi kasus (backup rutin) dan
    memakai tool yang umum ada di VM Linux (`cron`, `rsync`).
  - `rsync -a` mempertahankan atribut file (permission, timestamp) dan hanya
    menyalin bagian yang berubah, sehingga lebih efisien daripada `cp -r`.
- Data yang dipakai adalah data contoh kecil (`data_penting.txt` dan
  `konfigurasi.conf`) supaya proses backup cepat dan mudah diamati.

## Kendala saat build/run

1. **Line ending CRLF dari Windows.**
   - Gejala: script Bash dari Windows memiliki `\r\n`; di Linux shebang menjadi
     `#!/bin/bash\r` sehingga berpotensi gagal dengan
     `bad interpreter: /bin/bash^M`.
   - Solusi: `provision.sh` dikonversi ke LF, ditambah pengaman
     `sed -i 's/\r$//' provision.sh` di Dockerfile, dan dibuat `.gitattributes`
     (`*.sh text eol=lf`, `Dockerfile text eol=lf`).

2. **Izin eksekusi script.**
   - `COPY provision.sh .` tidak otomatis membuat file executable.
   - Solusi: `RUN chmod +x provision.sh` di Dockerfile. Tanpa ini, entrypoint
     `./provision.sh` akan gagal `Permission denied`.

3. **Package placeholder di Dockerfile.**
   - Skeleton masih berisi `__ISI_PACKAGE_YANG_DIBUTUHKAN__`.
   - Solusi: install `cron`, `rsync`, `curl`, `ca-certificates`, dan `procps`
     memakai `apt-get install -y --no-install-recommends`, lalu hapus cache
     `/var/lib/apt/lists/*` agar image tidak membengkak.

4. **Cron di dalam container.**
   - `cron` tidak otomatis berjalan saat container start karena container tidak
     memakai systemd. Solusi: `service cron start` di `provision.sh`, lalu
     container dijaga hidup dengan `tail -f /dev/null`.
   - Saat build muncul pesan `invoke-rc.d: policy-rc.d denied execution of start`;
     ini normal di image Docker dan bukan error, karena cron baru dijalankan
     saat runtime oleh `provision.sh`.

5. **Pemantauan proses di container hidup.**
   - `docker exec` dipakai untuk memeriksa `crontab -l`, proses `cron`,
     isi folder backup, dan `/var/log/otomasi.log`.
   - Semua output disimpan ke folder `bukti/`.

## Bukti otomasi berjalan

- `docker build -t foodgo-custom-vm .` berhasil; log ada di
  `bukti/docker-build.log`.
- Container dijalankan dengan `docker run -d --name foodgo-custom-vm foodgo-custom-vm`
  dan berstatus `Up` (`bukti/docker-ps.txt`).
- Saat startup, `provision.sh` mencatat:
  - `Provisioning dimulai - simulasi VM baru menyala`
  - `Data contoh awal berhasil dibuat di /data/mau_dibackup`
  - `Script backup dibuat di /opt/provision/backup.sh`
  - `Cronjob terdaftar: backup otomatis setiap 1 menit`
  - `Cron aktif, Provisioning selesai`
- Setelah ±70 detik, jumlah folder backup bertambah dari 1 menjadi 2:
  - `backup-20261207-144733`
  - `backup-20261207-144801`
- Log cron mencatat `[CRON] Backup berhasil ke ...` untuk backup kedua
  (`bukti/docker-exec-after-cron.txt`).
- `diff -r /data/mau_dibackup <folder-backup>` menghasilkan **identik**
  (`bukti/docker-exec-isi-backup.txt`).
- Setelah container dibiarkan hidup ±8,5 menit, jumlah folder backup mencapai
  **10** dan log terus bertambah setiap menit
  (`bukti/docker-exec-final.txt`). Ini membuktikan cron berjalan berulang,
  bukan hanya sekali saat startup.

## Fungsi tiap bagian `provision.sh`

| Bagian | Fungsi | Jika dihapus/diubah |
|---|---|---|
| `#!/bin/bash` | Menentukan interpreter script. | Script bisa dijalankan oleh shell lain atau gagal jika dieksekusi langsung. |
| `set -euo pipefail` | Hentikan script saat ada error, variabel kosong, atau pipe gagal. | Error bisa terlewat dan container tetap terlihat "sukses" padahal backup gagal. |
| Variabel `LOG_FILE`, `SOURCE_DIR`, `BACKUP_DIR`, `BACKUP_SCRIPT` | Memusatkan path agar mudah diubah. | Path harus diubah di banyak tempat; rawan salah. |
| `mkdir -p` + `touch "$LOG_FILE"` | Menyiapkan folder dan file log. | `tee -a` bisa gagal jika folder/file log belum ada. |
| Fungsi `log()` | Menulis pesan dengan timestamp ke stdout dan file log. | Tidak ada jejak waktu proses provisioning. |
| Blok pembuatan data contoh | Mengisi `data_penting.txt` dan `konfigurasi.conf` jika belum ada. | Folder sumber kosong, backup tidak membuktikan apa pun. |
| Heredoc `backup.sh` | Membuat script backup yang dijalankan cron. | Cron tidak punya script untuk dieksekusi. |
| `chmod +x "$BACKUP_SCRIPT"` | Memberi izin eksekusi pada `backup.sh`. | Cron gagal menjalankan backup (`Permission denied`). |
| `echo "* * * * * ..." \| crontab -` | Mendaftarkan jadwal backup setiap menit. | Backup hanya berjalan sekali saat provisioning, tidak terjadwal. |
| `"$BACKUP_SCRIPT"` | Menjalankan backup pertama saat startup. | Tidak ada backup awal; harus menunggu cron berikutnya. |
| `service cron start` | Menyalakan daemon cron di container. | Cron tidak berjalan; backup berikutnya tidak pernah dibuat. |
| `tail -f /dev/null` | Menjaga container tetap hidup agar cron bisa diamati. | Container langsung exit setelah provisioning; cron ikut mati. |

### Eksperimen menghapus satu baris

Baris yang dihapus: `service cron start`.

Hasil (`bukti/docker-exec-tanpa-cron.txt`):

- Proses `cron` **tidak berjalan** (`ps -ef` tidak menemukan `/usr/sbin/cron`).
- Folder backup tetap **1** setelah ±70 detik (hanya backup awal dari
  `"$BACKUP_SCRIPT"`), tidak bertambah seperti container normal yang mencapai
  2 folder.
- Log tetap menulis `Cron aktif, Provisioning selesai` karena baris log tersebut
  tidak ikut dihapus; ini menunjukkan bahwa log saja tidak cukup, harus
  diverifikasi dengan `ps` dan isi folder backup.

Kesimpulan: baris `service cron start` adalah penghubung antara konfigurasi
crontab dan eksekusi nyata. Tanpa baris itu, jadwal backup hanya tercatat tetapi
tidak pernah dijalankan.

## Estimasi biaya cloud (ringkasan)

- Kebutuhan: 1 vCPU, RAM 1 GiB, disk 8–20 GiB, uptime 24/7.
- Kandidat: AWS EC2 `t2.micro` (1 vCPU burstable, 1 GiB RAM) atau `t3.micro`.
- Estimasi on-demand `us-east-1`, 730 jam/bulan, setelah Free Tier:
  - EC2 t2.micro: ±US$8,47
  - EBS gp3 8 GiB: ±US$0,64
  - Public IPv4: ±US$3,65
  - Data transfer kecil: ±US$0,00
  - **Total: ±US$12,76/bulan** (sekitar Rp204.000 dengan kurs Rp16.000/US$).
- Selama masih dalam kuota Free Tier, komponen compute/EBS bisa US$0; angka di
  atas berlaku setelah kuota/masa Free Tier berakhir. Perhitungan lengkap ada
  di `README.md` poin 3.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-05 | Gemini | jenis backup itu ada apa aja dan jelaskan perbedaanya | Menjelaskan perbedaan pola eksekusi one-shot, scheduled (cron), dan continuous loop, juga menjelaskan perbedaan full backup dan incremental | menambah pengetahuan dasar untuk skenario backup di provision.sh menggunakan cron terjadwal tiap menit dan tetap menjaga container hidup. |
| 2026-12-07 | OpenCode (AI coding agent) | Bantu lengkapi Dockerfile, konversi line ending CRLF ke LF, jalankan build/run, buat bukti eksekusi, dan susun estimasi biaya AWS EC2 | Saran package yang perlu di-install, cara aman menangani CRLF/chmod, perintah `docker exec` untuk verifikasi, serta kerangka perhitungan biaya t2.micro + EBS + IPv4 | Semua saran diverifikasi dengan eksekusi nyata di laptop (build, run, cron, `docker exec`), lalu hasil/log aktual dicatat ulang di `JURNAL.md`, `README.md`, dan folder `bukti/`. |
