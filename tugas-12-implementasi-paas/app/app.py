"""
Tugas 12 - Aplikasi Flask sederhana untuk dideploy ke platform PaaS.
"""

import os
import datetime
from flask import Flask, jsonify

app = Flask(__name__)

NAMA_KELOMPOK = "JADWALKAN"
WIB = datetime.timezone(datetime.timedelta(hours=7))


@app.route("/")
def index():
    waktu_server = datetime.datetime.now(WIB).strftime("%Y-%m-%d %H:%M:%S")
    # TODO 1: kembalikan response yang menampilkan NAMA_KELOMPOK dan
    # waktu server saat ini (datetime.datetime.now()).
    return (
        f"<h2>Foodgo Servive - Implementasi PAAS</h2>"
        f"<p>Nama Kelompok: {NAMA_KELOMPOK}</p>"
        f"<p>Waktu Server: {waktu_server}</p>"
    )


@app.route("/health")
def health():
    # TODO 2: kembalikan JSON status sehat, mis. {"status": "ok", "timestamp": ...}
    return jsonify({"status": "ok",
        "kelompok": NAMA_KELOMPOK,
        "timestamp": datetime.datetime.now().isoformat()}), 200


if __name__ == "__main__":
    # Platform PaaS umumnya menyediakan PORT lewat environment variable.
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
