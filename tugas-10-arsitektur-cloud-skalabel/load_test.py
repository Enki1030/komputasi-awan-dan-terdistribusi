"""
Tugas 10 - Load Test Sederhana

Mengirim banyak request konkuren ke Load Balancer (http://localhost:8080)
dan menghitung berapa kali masing-masing instance app menangani request,
untuk membuktikan distribusi beban.
"""

import urllib.request
import threading
import time
from collections import Counter

TARGET_URL = "http://localhost:8080/"
TOTAL_REQUESTS = 300
CONCURRENCY = 30

hasil = Counter()
lock = threading.Lock()


semafor = threading.Semaphore(CONCURRENCY)


def ekstrak_instance_id(body: str) -> str:
    """Ambil INSTANCE_ID dari body response app.py."""
    body = body.strip()
    if ":" in body:
        return body.rsplit(":", 1)[-1].strip()
    return body or "UNKNOWN"


def kirim_request():
    # TODO 1: lakukan GET request ke TARGET_URL, baca body response
    # (yang berisi INSTANCE_ID dari app/app.py), lalu update `hasil`
    # (Counter) dengan lock supaya thread-safe.
    with semafor:
        try:
            with urllib.request.urlopen(TARGET_URL, timeout=10) as resp:
                body = resp.read().decode("utf-8", errors="replace")
                # TODO 2: ekstrak instance_id dari `body` sesuai format response
                # yang kalian buat di app.py
                instance_id = ekstrak_instance_id(body)
                with lock:
                    hasil[instance_id] += 1
        except Exception as e:
            with lock:
                hasil[f"ERROR: {type(e).__name__}"] += 1


def main():
    hasil.clear()
    print(f"Mengirim {TOTAL_REQUESTS} request dengan concurrency {CONCURRENCY} ...")
    start = time.time()

    threads = []
    for _ in range(TOTAL_REQUESTS):
        t = threading.Thread(target=kirim_request, daemon=True)
        threads.append(t)
        t.start()
        # TODO 3: batasi jumlah thread aktif bersamaan sesuai CONCURRENCY
        # (mis. dengan semaphore, atau proses batch per CONCURRENCY thread).

    for t in threads:
        t.join()

    durasi = time.time() - start
    total_ok = sum(v for k, v in hasil.items() if not str(k).startswith("ERROR"))
    total_err = sum(v for k, v in hasil.items() if str(k).startswith("ERROR"))
    print(f"\nSelesai dalam {durasi:.2f} detik")
    print(f"Total sukses: {total_ok}, total error: {total_err}")
    print("Distribusi beban per instance:")
    for instance_id, jumlah in hasil.most_common():
        persen = (jumlah / TOTAL_REQUESTS) * 100 if TOTAL_REQUESTS else 0
        print(f"  {instance_id}: {jumlah} request ({persen:.1f}%)")


if __name__ == "__main__":
    main()
