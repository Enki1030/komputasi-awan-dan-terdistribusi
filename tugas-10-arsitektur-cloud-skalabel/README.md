# Tugas 10 (Pekan 10) — Arsitektur Cloud yang Skalabel

**Materi terkait:** Workload Distribution, Resource Pooling, Dynamic/Horizontal/Vertical Scalability, Load Balancing.

## Studi Kasus

Situs web tiket konser "TicketGo" **mogok total** karena tidak mampu menangani lonjakan **1 juta pengguna dalam 1 menit** saat penjualan tiket dibuka (fenomena *thundering herd*). Server tunggal mereka kehabisan koneksi dan CPU 100% dalam hitungan detik.

## Tugas Kelompok

Simulasikan (di laptop, memakai Docker Compose) sebuah arsitektur dengan **Load Balancer** di depan **beberapa instance aplikasi identik**, lalu buktikan dengan load test sederhana bahwa distribusi beban benar-benar terjadi.

### Yang Sudah Disediakan

- `app/app.py` — skeleton server HTTP super sederhana yang mengembalikan ID instance-nya sendiri (supaya kalian bisa melihat request mana ditangani instance mana).
- `nginx/nginx.conf` — skeleton konfigurasi Nginx sebagai Load Balancer, dengan 3 backend (`app1`, `app2`, `app3`).
- `docker-compose.yml` — skeleton yang menjalankan 3 instance `app` + 1 `nginx` sebagai LB.
- `load_test.py` — skeleton script pengirim request konkuren untuk menguji distribusi beban.

### Langkah Kerja

1. Lengkapi `# TODO` di `app/app.py` (kembalikan `INSTANCE_ID` dari environment variable di response).
2. Lengkapi `# TODO` di `nginx/nginx.conf` (buat `upstream` block berisi 3 backend, gunakan di `proxy_pass`).
3. Jalankan:
   ```bash
   docker compose up --build
   ```
4. Lengkapi `load_test.py` untuk mengirim **N request konkuren** (mis. 300 request, 30 thread) ke `http://localhost:8080/`, lalu hitung berapa kali masing-masing instance (`app1`/`app2`/`app3`) menangani request — buktikan beban **terdistribusi**, bukan selalu ke satu instance saja.
5. **Simulasikan scale-up manual**: tambah 1 instance lagi (`app4`) di `docker-compose.yml` + `nginx.conf`, restart, ulangi load test, bandingkan distribusi beban.
6. **Simulasikan Vertical Scaling** untuk perbandingan: jalankan **1 instance saja** tapi beri batas resource lebih besar (`docker run --cpus=2 --memory=1g ...` atau field `deploy.resources` di compose), lakukan load test yang sama, catat latensi/kegagalan dibanding skenario horizontal 3 instance.

## Analisis yang Wajib Ditulis di `README.md`

1. Bukti distribusi beban (angka request per instance) dari load test horizontal.
2. Perbandingan hasil **Horizontal Scaling (3-4 instance kecil)** vs **Vertical Scaling (1 instance besar)** — mana yang lebih tangguh untuk skenario *thundering herd* seperti TicketGo, dan kenapa.
3. Jelaskan **keterbatasan simulasi ini** dibanding *auto-scaling* cloud sungguhan (mis. AWS Auto Scaling Group): di sini kalian menambah instance **manual**, sedangkan cloud asli menambah/mengurangi instance **otomatis berdasarkan metrik** (CPU, jumlah request) tanpa campur tangan manusia. Jelaskan komponen apa yang dibutuhkan agar proses manual kalian bisa jadi otomatis (mis. metric collector + auto-scaler + health check).

## Struktur Submission

```
tugas-10-arsitektur-cloud-skalabel/
├── README.md
├── JURNAL.md
├── docker-compose.yml
├── app/
│   └── app.py
├── nginx/
│   └── nginx.conf
├── load_test.py
└── bukti/          # Output load test (horizontal vs vertical), screenshot docker compose ps
```

## Rubrik Penilaian (Tugas 10)

| Komponen | Bobot | Kriteria |
|---|---|---|
| LB & multi-instance berjalan | 30% | Nginx berhasil mendistribusikan request ke ≥3 instance berbeda |
| Load test & bukti distribusi | 25% | Angka konkret request per instance, bukan klaim tanpa data |
| Analisis Horizontal vs Vertical | 25% | Perbandingan berbasis hasil eksperimen sendiri, bukan teori generik |
| Analisis keterbatasan vs auto-scaling nyata | 10% | Paham perbedaan simulasi manual vs mekanisme otomatis di cloud asli |
| Proses & kontribusi kelompok | 10% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya konsep umum load balancing ke AI; **tidak boleh** meminta AI menuliskan isi `# TODO` di `app/app.py`, `nginx/nginx.conf`, atau `load_test.py`. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib mencatat apa yang terjadi jika satu instance `app` dimatikan saat load test berjalan (jalankan skenario ini dan catat hasilnya, jangan cuma diklaim tanpa data).


## Penjelasan Analisis Kami (Hasil Eksperimen & Analisis)
Seluruh pengujian di kami dijalankan dengan memakai load_test.py dengan konfigurasi standar 300 request dan concurrency 30 (kecuali skenario uji matikan 1 instance, 5000 request).

#### 1 Bukti Distribusi Beban (horizontal Scaling)
Dengan Nginx sebagai Load Balancer di depan instance, beban request terbagi merata ke setiap instance yang aktif:

| Skenario | `app1` | `app2` | `app3` | `app4` | Total Sukses / Error | Bukti |
|---|---|---|---|---|---|---|
| **3 Instance** | 100 (33.3%) | 100 (33.3%) | 100 (33.3%) | - | 300 / 0 | [`hasil 3 instance.png`](bukti/hasil%203%20instance.png)
| **4 Instance (Scale-up)** | 75 (25.0%) | 75 (25.0%) | 75 (25.0%) | 75 (25.0%) | 300 / 0 | [`hasil 4 instance.png`](bukti/hasil%204%20instance.png) |

`*Gambar dibawah sesuai urutan tabel*
![](../tugas-10-arsitektur-cloud-skalabel/bukti/hasil%203%20instance.png)
![](../tugas-10-arsitektur-cloud-skalabel/bukti/hasil%204%20instance.png)


Saat jumlah instance ditambah dari 3 ke 4 (app4), pembagian beban langsung bergeser dari 1/3 (33.3%) menjadi 1/4 (25.0%) per instance / app. Ini menunjukkan request tidak ditumpuk di satu server saja.

#### 2. Perbandingan Horizontal Scaling vs Vertical Scaling

| Skenario | Durasi Total | Throughput | Latensi Rata-rata (`avg`) | Latensi `min` – `max` | Error | Bukti |
|---|---|---|---|---|---|---|
| **Horizontal (3 instance + Nginx)** | 0.74 detik | 407.9 req/s | 69.6 ms | 53.7 – 115.9 ms | 0 | [`hasil 3 instance.png`](bukti/hasil%203%20instance.png) |
| **Horizontal (4 instance + Nginx)** | 0.71 detik | 422.6 req/s | 66.4 ms | 53.3 – 86.8 ms | 0 | [`hasil 4 instance.png`](bukti/hasil%204%20instance.png) |
| **Vertical (1 instance, `CPU=2 memory=1GB`)** | 15.75 detik | 19.0 req/s | 1436.9 ms | 53.6 – 4072.8 ms | 0 | [`bukti vertical scalling.png`](bukti/bukti%20vertical%20scalling.png) |

*Gambar dibawah sesuai urutan tabel*
![](../tugas-10-arsitektur-cloud-skalabel/bukti/hasil%203%20instance.png)
![](../tugas-10-arsitektur-cloud-skalabel/bukti/hasil%204%20instance.png)
![](../tugas-10-arsitektur-cloud-skalabel/bukti/bukti%20vertical%20scalling.png)


**Kesimpulan untuk kasus *thundering herd* TicketGo (1 juta user dalam 1 menit):**
**Horizontal Scaling jauh lebih cocok** daripada Vertical Scaling berdasarkan hasil uji coba kami dan pengamatan kami, dengan alasan:
1. **Throughput & antrean koneksi:** Walaupun `app_vertical` diberi batas resource yang cukup besar (`2 CPU, 1 GB RAM`), ke 30 request tetap masuk ke **satu proses dan satu antrean** saja, sehingga latensi rata-rata melonjak menjadi **1436.9 ms** (terburuk **4072.8 ms**) dan throughput menurun ke **19.0 req/s** (kurang lebih 20x lebih lambat dibanding horizontal scaling). Pada arsitektur horizontal, Nginx membagi tugas ke 3–4 container / instance berbeda sehingga rata-rata latensi stabil di **66–70 ms** dan throughput mencapai **407–422 req/s**.
2. **Ketahanan terhadap kegagalan (*Fault Tolerance*):** Pada uji mematikan 1 container di tengah 5000 request (`docker compose stop app2`, kita bisa lihat di [`stop 1 instance.png`](bukti/stop%201%20instance.png)), `app2` berhenti di 591 request (11.8%) dan Nginx otomatis mengalihkan sisa request ke `app1` (2204) dan `app3` (2205) dengan 0 error. Sedangkan, pada Vertical Scaling hanya ada 1 container sehingga jika `app_vertical` crash saat penjualan tiket dibuka, seluruh situs TicketGo langsung lumpuh total (*Single Point of Failure*).
3. **Batas fisik mesin:** Pada simulasi lokal, app1–app3 tidak dibatasi resource di `docker-compose.yml` dan beban `app.py` hanya `time.sleep(0.05)`, namun di server asli satu mesin pasti memiliki batas pada CPU, RAM, dan koneksi jaringan fisik, berbeda dengan  Horizontal Scaling yang kapasitasnya bisa terus ditambah instance-nya.

#### 3. Keterbatasan Uji coba kami vs *Auto-Scaling* Cloud Sungguhan
Simulasi memakai Docker Compose + Nginx di laptop kami masih memiliki beberapa keterbatasan dibanding layanan *auto-scaling* di cloud nyata (seperti AWS Auto Scaling Group atau Kubernetes HPA) diantaranya yaitu:
- **Penambahan/pengurangan instance masih manual:** Untuk menambah app4, kami harus mengedit `docker-compose.yml` dan `nginx/nginx.conf` secara manual lalu menjalankan `docker compose up -d` dan `docker compose restart nginx`. Di cloud asli, jumlah instance bertambah dan berkurang secara otomatis sesuai trafik yang terjadi tanpa campur tangan manusia
- **Belum ada pengumpulan metrik otomatis:** Sistem simulasi ini tidak memantau CPU, penggunaan memori, atau jumlah request/detik secara *real-time* untuk memicu scaling
- **Belum ada pengambil keputusan skala otomatis:** Di cloud asli dibutuhkan komponen *auto-scaler* yang membaca metrik lalu menjalankan aturan ambang batas (misalnya: tambah 2 instance jika rata-rata CPU > 90% atau antrean request meningkat)

Supaya cara manual pada uji coba ini bisa berubah menjadi otomatis, butuh beberapa komponen tambahan yaitu:
1. **Metric Collector:** bertugas mengumpulkan data kondisi sistem secara *real-time*, seperti persentase CPU, penggunaan RAM, dan jumlah request per detik
2. **Auto-Scaler**: komponen pengambil keputusan yang membaca data dari *metric collector* lalu menyebabkan pembuatan atau penghapusan container/instance otomatis saat melewati batas yang ditentukan
3. **Health Check Aktif & Service Discovery**: melakukan pengecekan berkala ke tiap instance dan  mendaftarkan atau menghapus instance ke konfigurasi Load Balancer tanpa perlu mengedit `nginx.conf` dan me-restart Nginx secara manual