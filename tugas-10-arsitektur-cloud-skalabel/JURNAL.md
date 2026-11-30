# Jurnal Proses — Tugas 10

## Setup Nginx & multi-instance
- **Konfigurasi:** app_backend di nginx/nginx.conf mengarahkan trafik port 8000:80 (mapped ke 80 di container Nginx) dan tiga app identik (app1:8000, app2:8000, app3:8000) menggunakan algoritma default round-robin.
- **Kendala saat konfigurasi upstream:** 
1. Saat menambahkan app ke 4, container app4 sudah berstatus Up di docker compose ps, tetapi beban awalnya tetap hanya terbagi ke 3 instance (app1–app3) karena baris server app4:8000; belum diaktifkan / ditambahkan ke blok upstream (masih diberi komen barisnya) kemudian container nginx perlu di-restart (docker compose restart nginx) agar membaca ulang file konfigurasi yang ditambahkan,
2. Saat menjalankan 1 app dengan docker run (vertical scaling), terminal(kode py) tidak memberitahu kalau ternyata app1 sudah listen sehingga stuck saat uji coba, namun ternyata container sebenarnya sudah aktif (Up) dan siap melayani request.

## Hasil Load Test Horizontal (3 instance)
##### Distribusi request per instance: 
![](../tugas-10-arsitektur-cloud-skalabel/bukti/docker%20compose%20ps.png)
![](../tugas-10-arsitektur-cloud-skalabel/bukti/hasil%203%20instance.png)
(300 request, concurrency 30, **bukti:** bukti/docker compose ps.png, bukti/hasil 3 instance.png atau 2 gambar diatas)
- **Durasi total:** 0.74 detik (407.9 req/s)
- **Total sukses:** 300, total error: 0
- **Latensi:** avg = 69.6 ms, min = 53.7 ms, max = 115.9 ms
- **Distribusi request per instance:**
1. app1: 100 request (33.3%)
2. app2: 100 request (33.3%)
3. app3: 100 request (33.3%)

## Hasil Setelah Scale-up (4 instance)
##### Distribusi request per instance: 
![](../tugas-10-arsitektur-cloud-skalabel/bukti/hasil%204%20instance.png)
(300 request, concurrency 30, **bukti:** bukti/hasil 4 instance.png atau gambar diatas)
- **Durasi total:** 0.71 detik (422.6 req/s)
- **Total sukses:** 300, total error: 0
- **Latensi:** avg = 66.4 ms, min = 53.3 ms, max = 86.8 ms
- **Distribusi request per instance:**
1. app1: 75 request (25.0%)
2. app2: 75 request (25.0%)
3. app3: 75 request (25.0%)
4. app4: 75 request (25.0%)

Perbandingan singkat: Dengan 4 instance, tiap app mendapatkan 75 request (25%) semua. Durasi total sedikit lebih cepat dari 3 instance (0.71 dtk vs 0.74 dtk) dan latensi paling lamanya turun dari 115.9 ms ke 86.8 ms.

## Hasil Uji Mematikan 1 Instance Saat Load Test Berjalan  (3 App jadi 2 App)
![](../tugas-10-arsitektur-cloud-skalabel/bukti/stop%201%20instance.png)
(5000 request, concurrency 30, menjalankan docker compose stop app2 di tengah pengujian, **bukti:** bukti/stop 1 instance.png atau pada gambar diatas)

- Pada pengujian 300 request(baseline), proses selesai dalam waktu (~0.7 detik) sedangkan penghentian container app2 membutuhkan waktu 3.3 detik, sehingga jumlah request dinaikkan sementara menjadi 5000 agar efek saat mematikan 1 instance/app terlihat jelas saat tes masih berjalan. 
- **Hasil pengamatan:**
1. **Durasi total:** 10.72 detik (466.4 req/s)
2. **Total sukses:** 5000, total error: 0
3. **Latensi:** avg = 63.4 ms, min = 52.2 ms, max = 120.7 ms
4. **Distribusi request:** app2 berhenti setelah menangani 591 request (11.8%); seluruh sisa request dialihkan merata ke app1 (2204 request / 44.1%) dan app3 (2205 request / 44.1%).
- **Kesimpulan:** Nginx mendeteksi kegagalan koneksi di app2 dan otomatis mengalihkan permintaan ke instance lain yang masih aman, sehingga klien tidak mengalami error, yang berdampak latensi max nya meningkat

## Hasil Vertical Scaling (1 instance besar)
##### Latensi/kegagalan dibanding horizontal:
![](../tugas-10-arsitektur-cloud-skalabel/bukti/bukti%20vertical%20scalling.png)
(1 instance app_vertical dengan cpu=2 memory=1GB tanpa Nginx, 300 request, concurrency 30, **bukti:** bukti/bukti vertical scalling.png atau pada gambar diatas)
- **Durasi total:** 15.75 detik (19.0 req/s)
- **Total sukses:** 300, total error: 0
- **Latensi:** avg = 1436.9 ms, min = 53.6 ms, max = 4072.8 ms
- **Distribusi:** 100% (300 request) ditangani oleh app_vertical.
- **Latensi/kegagalan dibanding horizontal (3 instance):**
1. Tidak ada request yang gagal (error = 0), tapi waktu selesainya jauh lebih lama dibanding 3 instance (15.75 detik vs 0.74 detik) dan throughput turun dari 407.9 req/s jadi 19.0 req/s
2. Rata-rata latensi naik dari 69.6 ms menjadi 1436.9 ms (dengan latensi terburuk sampai 4072.8 ms) karena 30 request menumpuk pada antrean satu proses server tunggal / container saja, berbeda dengan scaling horizontal yang membagi request ke beberapa instance / container / app terpisah.


## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 30-11-2026 | Gemini | Jelaskan konsep dari perbedaan horizontal dan vertical scaling secara umum dan kapan 2 cara ini cocok untuk digunakan | Vertical scaling (scale-up) berarti memperbesar kapasitas satu mesin (menambah CPU/RAM), mirip mempercepat satu kasir minimarket; simpel tanpa load balancer, tapi mentok di batas hardware dan berisiko single point of failure. Horizontal scaling (scale-out) berarti menambah jumlah mesin/kasir yang bekerja paralel di belakang pengatur antrean (load balancer), sehingga beban terbagi dan sistem tetap berjalan walau satu mesin mati. | Jawaban ai ini dipakai sebagai kerangka berpikir saat menyusun poin perbandingan arsitektur dan menuliskan kesimpulan jurnal berdasarkan docker yng di jalankan |
|||||
