# Simulasi "VM Linux kustom" - pakai base image OS penuh, BUKAN slim/alpine,
# supaya mendekati pengalaman provisioning VM (banyak tool tersedia).
FROM ubuntu:22.04

# Install tool yang dibutuhkan skenario backup otomatis:
# - cron   : penjadwal backup tiap menit
# - rsync  : menyalin isi folder sumber ke folder backup
# - curl   : utilitas jaringan untuk pengecekan/debug di dalam "VM"
# - ca-certificates : sertifikat CA agar curl HTTPS tidak gagal verifikasi
# - procps : menyediakan ps/pgrep untuk memantau proses di dalam container
RUN apt-get update && apt-get install -y --no-install-recommends \
        cron \
        rsync \
        curl \
        ca-certificates \
        procps \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /opt/provision

COPY provision.sh .
# Pastikan script executable dan memakai line ending LF (aman jika file dari Windows).
RUN sed -i 's/\r$//' provision.sh && chmod +x provision.sh

# Entrypoint menjalankan provision.sh saat container start
# (simulasi user-data script yang jalan otomatis saat VM cloud pertama kali menyala).
ENTRYPOINT ["./provision.sh"]
