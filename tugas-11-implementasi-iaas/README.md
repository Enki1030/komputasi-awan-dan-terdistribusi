# Tugas 11 (Pekan 11) — Implementasi IaaS

**Materi terkait:** Infrastructure as a Service (IaaS).

## Studi Kasus

Sebuah perusahaan butuh **server Linux kustom** untuk menjalankan script otomasi internal (mis. backup rutin, pembersihan log, health check) dengan **biaya minimal**.

## Kenapa Docker, Bukan AWS/Azure Free Tier?

Materi IaaS biasanya diajarkan dengan provisioning VM sungguhan di AWS EC2/Azure Free Tier. Di kelas ini, kita **sengaja mengganti dengan Docker container** sebagai simulasi VM, supaya:
- Tidak ada risiko tidak sengaja kena biaya (VM cloud tetap bisa menagih walau "free tier" jika lupa dimatikan, kena data transfer, dsb).
- Tidak perlu kartu kredit/verifikasi identitas untuk daftar akun cloud.
- Semua bisa dikerjakan offline di laptop, kapan saja, tanpa kuota internet besar.

**Konsekuensi yang harus kalian sadari dan analisis** (bagian penting dari penilaian tugas ini): container Docker **bukan virtualisasi penuh** seperti VM sungguhan — container berbagi kernel dengan host, sedangkan VM (baik on-premise via VirtualBox maupun di cloud) punya kernel sendiri yang terisolasi penuh lewat hypervisor. Ini akan kalian bahas di bagian analisis.

## Tugas Kelompok

1. Buat `Dockerfile` yang mensimulasikan "VM Linux kustom" — mulai dari base image OS penuh (bukan `-slim`/`-alpine`), lalu install tools yang dibutuhkan skrip otomasi kalian (mis. `cron`, `rsync`, `curl`).
2. Tulis `provision.sh` — script Bash otomasi **perusahaan** yang benar-benar berguna, pilih salah satu skenario (atau buat versi kalian sendiri, jelaskan di README):
   - **Backup otomatis**: mem-backup sebuah folder ke folder lain terjadwal (pakai `cron`).
   - **Log rotation & cleanup**: menghapus/mengompres log lebih dari N hari.
   - **Health check**: mengecek periodik apakah sebuah service (mis. port tertentu) masih hidup, dan mencatat ke file log jika mati.
3. `Dockerfile` harus meng-copy `provision.sh` ke dalam image dan menjalankannya sebagai bagian dari startup container (simulasi: begitu "VM" menyala, otomasi langsung aktif — seperti *user data script* di EC2).
4. Buktikan otomasi benar-benar berjalan di dalam container (mis. tunjukkan file backup baru muncul, atau log rotation terjadi, atau health check mendeteksi service mati) — screenshot/log di `bukti/`.

## Cara Menjalankan

```bash
docker build -t foodgo-custom-vm .
docker run --rm -it foodgo-custom-vm
```

## Analisis yang Wajib Ditulis di `README.md`

1. Jelaskan mengapa skenario ini termasuk **IaaS** (bukan PaaS/SaaS) — kaitkan dengan siapa yang bertanggung jawab mengelola apa (OS, runtime, aplikasi) di model IaaS.
2. Jelaskan **perbedaan Docker container vs VM sungguhan** (isolasi kernel, overhead, use case mana yang lebih cocok untuk container vs VM) — dan kapan simulasi Docker ini **tidak cukup** merepresentasikan IaaS asli (mis. jika perusahaan butuh kernel Linux custom atau OS berbeda dari host).
3. Estimasi kasar: jika ini benar-benar di-deploy ke VM cloud (mis. AWS EC2 t2.micro Free Tier), instance seperti apa yang dibutuhkan dan berapa biayanya jika keluar dari batas free tier?


## Hasil Analisis

### 1. Mengapa Skenario Ini Termasuk IaaS (Bukan PaaS atau SaaS)?

Skenario server Linux kustom FoodGo ini masuk ke model **Infrastructure as a Service (IaaS)** karena perusahaan menyewa sumber daya komputasi dasar (komputasi, *storage*, dan jaringan virtual) lalu memegang kendali penuh mulai dari level **Sistem Operasi (OS)** ke atas.

Dalam pembagian tanggung jawab (*Shared Responsibility Model*) di IaaS, batas pengelolaannya terbagi seperti ini:

* **Dikelola oleh Penyedia Cloud:** Penyedia hanya mengurus perangkat keras fisik (server, disk penyimpanan, jaringan data center) dan lapisan virtualisasi (*hypervisor*) yang menjalankan VM. Penyedia tidak mengatur OS apa yang dipasang atau perintah apa yang dijalankan di dalamnya.
* **Dikelola oleh Tim IT Perusahaan:**
  * **Sistem Operasi (OS):** Perusahaan bebas memilih distro Linux penuh (`ubuntu:22.04`), mengatur hak akses file dan direktori (`chmod +x`), sampai menginstal paket level sistem (`apt-get install cron rsync curl`).
  * **Runtime & Lingkungan Eksekusi:** Perusahaan mengonfigurasi sendiri layanan latar belakang (*daemon* seperti `cron`), direktori kerja (`/opt/provision`), serta *environment variables*.
  * **Aplikasi & Data:** Perusahaan menulis, menjalankan, dan memelihara skrip otomasinya sendiri (`provision.sh`) beserta file log yang dihasilkan (`/opt/provision/provision.log`).

**Kenapa bukan PaaS atau SaaS?**
* **Bukan PaaS (Platform as a Service):** Di PaaS, lapisan OS dan *runtime* dikunci serta dikelola penuh oleh penyedia. Pengguna cuma bisa mengunggah kode aplikasi tanpa punya akses *root* untuk menjalankan `apt-get install` atau mengatur *cron job* di level sistem operasi seperti yang dibutuhkan FoodGo.
* **Bukan SaaS (Software as a Service):** Di SaaS, pengguna cuma memakai aplikasi jadi lewat browser atau API tanpa menyentuh server, OS, maupun skrip otomasi sama sekali.

Karena FoodGo butuh kebebasan mengatur OS Linux dan menjadwalkan skrip internalnya sendiri dengan biaya seminimal mungkin, arsitektur yang dipakai di sini adalah IaaS.

### 2. Perbedaan Docker Container vs VM Sungguhan & Keterbatasan Simulasi

 Pada tugas ini Docker dipakai untuk mensimulasikan "**VM Linux kustom**", namun secara arsitektur `Docker container` dan `Virtual Machine (VM)` bekerja dengan cara yang berbeda:

**A. Isolasi Kernel:**
`Docker Container`: Merupakan shared kernel yaitu seluruh container berbagi satu kernel milik OS Laptop kita, yang diisolasi hanya proses, filesystem , dan jaringan lewat. `VM Sungguhan`: Mengisolasi penuh, tiap VM menjalankan OS dan kernel sendiri.

**B. Overhead & Waktu Startup:**
`Docker Container`: Sangat ringan (ukuran *image* ratusan MB, hanya proses aplikasi yang berjalan) dan menyala dalam hitungan **detik**. `VM Sungguhan`: Lebih berat karena harus memuat seluruh OS dan kernel terpisah (butuh alokasi RAM/CPU/disk tetap) serta waktu **booting** lebih lama (beberapa menit).

**C. Manajemen Layanan Sistem:**
`Docker Container`: Tidak menjalankan init system penuh (`systemd`) secara bawaan; pada `provision.sh`, layanan `cron` harus dinyalakan manual (`service cron start`) dan container ditahan tetap hidup dengan `tail -f /dev/null`. `VM Sungguhan`: Memiliki proses `init`/`systemd` penuh sejak booting, jadi layanan latar belakang seperti `cron` atau `rsyslog` otomatis berjalan seperti server fisik.

**Use Case Ideal:**
- `Docker Container`: Cocok untuk *microservices*, CI/CD, API/web app yang portabel.
- `VM Sungguhan`: Cocok untuk beban kerja yang butuh isolasi keamanan ketat, aplikasi *legacy*, atau server yang butuh konfigurasi OS/kernel khusus.

**Kapan Simulasi Docker Tidak Bisa Menggantikan VM Asli?**
Simulasi Docker tidak lagi memungkinkan untuk menangani IaaS sungguhan pada kasus seperti berikut ini:
1. **Kebutuhan Kernel Custom:** Karena container berbagi kernel dengan host, skrip di dalam container tidak bisa mengganti jenis kernel, memuat modul kernel sendiri (seperti modul *filesystem*).
2. **Perbedaan OS antara Host dan Guest:** Jika perusahaan butuh menjalankan server Linux di atas host Windows (atau sebaliknya) secara murni, Docker tidak bisa melakukannya, berbeda dengan VM yang bebas menjalankan OS apa pun selama didukung *hypervisor*.
3. **Isolasi Keamanan Multi-Tenant yang Ketat:** Pada skenario IaaS publik atau sistem yang memproses data sensitif dari banyak pihak, celah keamanan pada kernel di satu container bisa berdampak ke host dan container lain, sedangkan VM terisolasi penuh oleh *hypervisor*.
4. **Otomasi Infrastruktur yang Bergantung pada `systemd` / Perangkat Keras:** Aplikasi atau skrip admin yang mengandalkan unit `systemd`, manajemen partisi disk fisik tidak dapat disimulasikan secara penuh di dalam docker container standar.

### 3. Estimasi Spesifikasi dan Biaya Bulanan di Cloud (AWS EC2)

Skenario yang dipilih adalah **backup otomatis terjadwal** menggunakan `cron` + `rsync`. Beban kerjanya ringan: satu proses `cron`, penyalinan file kecil setiap menit, dan penulisan log. Kebutuhan minimum yang realistis untuk "VM" ini adalah:

| Kebutuhan | Estimasi |
|---|---|
| CPU | 1 vCPU (cukup untuk `cron` + `rsync`) |
| RAM | 1 GiB |
| Disk | 8–20 GiB (OS Ubuntu + data backup) |
| Jaringan | Rendah; tidak ada trafik publik selain SSH/administrasi |
| Uptime | 24/7 agar backup terjadwal tidak terlewat |

Instance **AWS EC2 t2.micro** (1 vCPU burstable, 1 GiB RAM) sudah memenuhi kebutuhan tersebut. Alternatif yang sedikit lebih modern adalah **t3.micro** (2 vCPU burstable, 1 GiB RAM) dengan harga yang hampir sama.

Estimasi biaya on-demand di region `us-east-1`, Linux, 730 jam/bulan, **setelah melewati batas Free Tier**:

| Komponen | Spesifikasi | Harga satuan (perkiraan) | Biaya/bulan |
|---|---|---:|---:|
| EC2 t2.micro | 1 vCPU, 1 GiB RAM, 730 jam | US$0,0116/jam | US$8,47 |
| EBS gp3 | 8 GiB volume root | US$0,08/GB-bulan | US$0,64 |
| Public IPv4 | 1 alamat, 730 jam | US$0,005/jam | US$3,65 |
| Data transfer keluar | ±10 GB/bulan (masih di bawah 100 GB gratis) | US$0,09/GB setelah 100 GB | US$0,00 |
| **Total** | | | **± US$12,76/bulan** |

Dengan kurs kasar Rp16.000/US$, totalnya sekitar **Rp204.000/bulan** (belum termasuk pajak, snapshot tambahan, atau biaya lain). Jika memakai `t3.micro`, biaya compute turun menjadi ±US$7,59/bulan sehingga totalnya sekitar **US$11,88/bulan**.

Catatan:

- Selama masih di dalam kuota **Free Tier** (umumnya 750 jam `t2.micro`/`t3.micro` per bulan untuk 12 bulan pertama, 30 GB EBS, dan 100 GB data transfer keluar), komponen compute/EBS bisa menjadi US$0. Namun **setelah kuota habis atau masa Free Tier berakhir**, tarif di atas berlaku.
- Jika VM hanya dinyalakan pada jam kerja (mis. 8 jam × 22 hari = 176 jam/bulan), biaya compute turun menjadi ±US$2,04/bulan, tetapi volume EBS tetap ditagih karena data harus disimpan.
- Harga AWS dapat berubah. Angka ini adalah estimasi kasar untuk perbandingan; verifikasi akhir sebaiknya memakai **AWS Pricing Calculator** dengan region dan skema Free Tier akun masing-masing.

## Struktur Submission

```
tugas-11-implementasi-iaas/
├── README.md      # Analisis IaaS + perbedaan Docker vs VM
├── JURNAL.md
├── Dockerfile
├── provision.sh
└── bukti/          # Bukti otomasi berjalan (log, screenshot)
```

## Rubrik Penilaian (Tugas 11)

| Komponen | Bobot | Kriteria |
|---|---|---|
| `Dockerfile` valid & ter-build | 20% | Image berhasil dibangun dari base OS penuh |
| Script otomasi benar-benar berfungsi | 35% | Bukti nyata (log/screenshot) otomasi berjalan sesuai skenario dipilih |
| Analisis IaaS & keterbatasan simulasi Docker | 30% | Paham perbedaan container vs VM, bukan sekadar definisi |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya opsi skenario otomasi apa saja yang umum dipakai; **tidak boleh** meminta AI menuliskan isi `provision.sh` atau `Dockerfile` secara lengkap. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib menjelaskan fungsi tiap bagian `provision.sh` yang kalian tulis, termasuk apa yang terjadi jika salah satu baris dihapus (coba sendiri dan catat hasilnya).
