# Bukti Eksekusi — Tugas 11 (Implementasi IaaS)

Folder ini berisi bukti nyata bahwa image Docker berhasil dibangun dan otomasi
backup terjadwal benar-benar berjalan di dalam container.

## File bukti

| File | Isi |
|---|---|
| `docker-build.log` | Log `docker build -t foodgo-custom-vm .` (image berhasil dibuat). |
| `docker-ps.txt` | Output `docker ps` saat container `foodgo-custom-vm` hidup. |
| `docker-run.log` | Log startup container dari `docker logs foodgo-custom-vm`. |
| `docker-exec-initial.txt` | Pemeriksaan awal via `docker exec`: crontab, proses cron, isi folder, log. |
| `docker-exec-after-cron.txt` | Pemeriksaan setelah ±70 detik: muncul backup kedua dari cron. |
| `docker-exec-isi-backup.txt` | Perbandingan isi folder sumber dengan folder backup (`diff -r` → identik). |
| `docker-exec-tanpa-cron.txt` | Eksperimen menghapus baris `service cron start`: cron tidak jalan dan backup tidak bertambah. |
| `docker-exec-final.txt` | Status akhir setelah ±8,5 menit: cron hidup, 10 folder backup, log bertambah tiap menit. |
| `screenshot-otomasi-cron.png` | Render visual dari `docker-exec-after-cron.txt`. |
| `screenshot-otomasi-final.png` | Render visual dari `docker-exec-final.txt`. |
| `screenshot-tanpa-cron.png` | Render visual dari `docker-exec-tanpa-cron.txt`. |
| `screenshot-docker-ps.png` | Render visual dari `docker-ps.txt`. |

## Perintah utama yang dipakai

```bash
docker build -t foodgo-custom-vm .
docker run -d --name foodgo-custom-vm foodgo-custom-vm
docker ps
docker logs foodgo-custom-vm
docker exec foodgo-custom-vm crontab -l
docker exec foodgo-custom-vm ps -ef
docker exec foodgo-custom-vm ls -la /data/mau_dibackup /data/tempat_backup
docker exec foodgo-custom-vm cat /var/log/otomasi.log
```

## Catatan lintas OS (Windows → Linux)

- `provision.sh` semula memiliki line ending **CRLF**. Di Linux, shebang menjadi
  `#!/bin/bash\r` sehingga muncul error `bad interpreter: /bin/bash^M`.
  File sudah dikonversi ke **LF**, dan Dockerfile juga menjalankan
  `sed -i 's/\r$//' provision.sh` sebagai pengaman.
- `chmod +x provision.sh` dilakukan di Dockerfile. Tanpa bit executable,
  entrypoint `./provision.sh` akan gagal dengan `Permission denied`.
- `.gitattributes` ditambahkan agar `*.sh` dan `Dockerfile` tetap memakai LF
  saat di-checkout di Windows maupun Linux.
