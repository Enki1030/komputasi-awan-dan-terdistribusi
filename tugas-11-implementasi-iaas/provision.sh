#!/bin/bash
# Tugas 11 - Script Otomasi Perusahaan
#
# Pilih SATU skenario di bawah (atau buat versi kalian sendiri, jelaskan di README.md):
#   1. Backup otomatis terjadwal # Kami memilih ini
#   2. Log rotation & cleanup
#   3. Health check periodik
#
# Skeleton ini memberi kerangka umum. Isi TODO sesuai skenario pilihan kelompok.

set -euo pipefail

LOG_FILE="/var/log/otomasi.log"
SOURCE_DIR="/data/mau_dibackup"
BACKUP_DIR="/data/tempat_backup"
BACKUP_SCRIPT="/opt/provision/backup.sh"

mkdir -p "$(dirname "$LOG_FILE")"
touch "$LOG_FILE"
mkdir -p "$SOURCE_DIR" "$BACKUP_DIR"

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$LOG_FILE"
}
log "Provisioning dimulai - simulasi VM baru menyala"

if [ ! -f "$SOURCE_DIR/data_penting.txt" ]; then
    echo "ID:01 | Voucher FoodGo | rp10000" > "$SOURCE_DIR/data_penting.txt"
    echo "app_env=production" > "$SOURCE_DIR/konfigurasi.conf"
    log "Data contoh awal berhasil dibuat di $SOURCE_DIR"
fi

cat << 'EOF' > "$BACKUP_SCRIPT"
#!/bin/bash
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')
DEST="/data/tempat_backup/backup-$(date '+%Y%m%d-%H%M%S')"
mkdir -p "$DEST"

if rsync -a /data/mau_dibackup/ "$DEST/"; then
    echo "$TIMESTAMP - [CRON] Backup berhasil ke $DEST" >> /var/log/otomasi.log
else 
    echo "$TIMESTAMP - [CRON] Gagal backup ke $DEST" >> /var/log/otomasi.log
fi
EOF

chmod +x "$BACKUP_SCRIPT"
log "Script backup dibuat di $BACKUP_SCRIPT"

echo "* * * * * $BACKUP_SCRIPT" | crontab -
log "Cronjob terdaftar: backup otomatis setiap 1 menit"

"$BACKUP_SCRIPT"

service cron start
log "Cron aktif, Provisioning selesai"

# Jaga container tetap hidup agar bisa diamati (hapus baris ini jika skenario
# kalian memang dimaksudkan untuk exit setelah selesai, mis. one-shot backup).
tail -f /dev/null
