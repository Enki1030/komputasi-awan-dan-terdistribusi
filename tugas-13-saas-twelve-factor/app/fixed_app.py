"""
Tugas 13 - Aplikasi "Sesudah" Audit Twelve-Factor App

list perbaikan dari bad_app.py
1. Kredensial, API key dan konfigurasi lainnya dipindahkan ke environment variables,
2. Mekanismee Fail-fast (Jika ada env yang belum di-set maka wajib di isi dahulu),
3. Tidak mencetak kredensil mentah ke log/output,
4. Tidak mencetak path lokal hardcode, log diarahkakn ke stdout/stderr.
"""

import sys
import logging
import os
from urllib.parse import urlparse
import requests

REQUIRED_ENV_VARS = (
    "DATABASE_URL",
    "PAYMENT_API_KEY",
    "PAYMENT_NOTIFY_URL",
)

ALLOWED_LOG_LEVELS = {
    "DEBUG": logging.DEBUG,
    "INFO": logging.INFO,
    "WARNING": logging.WARNING,
    "ERROR": logging.ERROR,
    "CRITICAL": logging.CRITICAL,
}


def setup_logger():
    logger = logging.getLogger("foodgo")
    raw_level = os.getenv("LOG_LEVEL", "").strip().upper() or "INFO"
    level = ALLOWED_LOG_LEVELS.get(raw_level, logging.INFO)
    logger.setLevel(level)

    if not logger.handlers:
        formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")

        # Log normal (DEBUG - WARNING) ke stdout
        stdout_handler = logging.StreamHandler(sys.stdout)
        stdout_handler.setLevel(logging.DEBUG)
        stdout_handler.addFilter(lambda record: record.levelno < logging.ERROR)
        stdout_handler.setFormatter(formatter)

        # Log error (ERROR - CRITICAL) ke stderr
        stderr_handler = logging.StreamHandler(sys.stderr)
        stderr_handler.setLevel(logging.ERROR)
        stderr_handler.setFormatter(formatter)

        logger.addHandler(stdout_handler)
        logger.addHandler(stderr_handler)
        logger.propagate = False

    if raw_level not in ALLOWED_LOG_LEVELS:
        logger.warning(
            "Nilai LOG_LEVEL '%s' tidak valid, menggunakan default INFO.",
            raw_level,
        )

    return logger


logger = setup_logger()

def load_config():
    config = {}
    missing = []

    for var in REQUIRED_ENV_VARS:
        value = os.getenv(var, "").strip()
        if not value:
            missing.append(var)
        else:
            config[var] = value

    if missing:
        daftar_kurang = ", ".join(missing)
        logger.error(
            "Konfigurasi kurang, Environment variable berikut wajib diisi: %s", daftar_kurang,
        )
        sys.exit(1)
    return config

def ringkas_database_url(database_url):
    parsed = urlparse(database_url)
    host = parsed.hostname or "unknown host"
    dbname = parsed.path.lstrip("/") or "unknown db"
    return f"host={host}, db={dbname}"

def kirim_notifikasi_pembayaran(user_id, jumlah, config):
    response = requests.post(
        config["PAYMENT_NOTIFY_URL"],
        headers={"Authorization": f"Bearer {config['PAYMENT_API_KEY']}"},
        json={"user_id": user_id, "jumlah": jumlah},
        timeout=10
    )
    return response.status_code

def catat_log(pesan):
    logger.info(pesan)

if __name__ == "__main__":
    config = load_config()
    info_db = ringkas_database_url(config["DATABASE_URL"])
    catat_log(f"Menghubungkan ke database: {info_db}")
    catat_log("Aplikasi dimulai.")
