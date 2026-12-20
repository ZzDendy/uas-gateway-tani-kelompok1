# Notulen Rapat Kelompok 1 — Koordinasi TBP-1

| | |
|---|---|
| Mata kuliah | Sistem Operasi (USA-WP2260110) — Kelas C, IoT & Smart Farming |
| Proyek | Rancang Bangun Gateway IoT Smart Farming Berbasis Linux/RTOS |
| Agenda | Koordinasi rancangan (Bab 1–3) dan integrasi awal TBP-1 |
| Hari/tanggal | menunggu konfirmasi anggota |
| Waktu | menunggu konfirmasi anggota |
| Tempat/media | menunggu konfirmasi anggota |
| Notulis | Dendy Zainal Mutaqien (R1) |

> **Status: DRAF yang disusun R1.** Tanggal, tempat, kehadiran, dan persetujuan R2/R3
> belum dikonfirmasi. Isi rapat merangkum keputusan desain TBP-1 yang dipakai pada
> dokumen Rancangan & Integrasi Awal dan folder proyek. Sebelum dikumpulkan, ketiga
> anggota mengisi kehadiran dan bagian Konfirmasi di akhir berkas.

## 1. Kehadiran

| Kode | Nama | NIM | Peran | Kehadiran | Paraf |
|---|---|---|---|---|---|
| R1 | Dendy Zainal Mutaqien | 250660121068 | Arsitek & Integrator; penyusun notulen | menyusun draft | (menyusul) |
| R2 | R. Sangga Buana | 250660121021 | Penyimpanan & Pemulihan; Kinerja & Memori (R4 digabung ke R2) | belum dikonfirmasi | (menyusul) |
| R3 | M. Azkal Azkiya | 250660121107 | Keamanan | belum dikonfirmasi | (menyusul) |

## 2. Agenda

1. Menetapkan lingkup TBP-1, pembagian peran R1–R4, dan nama VM kerja.
2. Menyepakati arsitektur host → VM → container → volume → perangkat klien.
3. Meninjau batas CPU/RAM, volume persisten, dan rencana penyimpanan K-4.
4. Elaborasi K-6 menjadi lapisan perangkat proyek.
5. Menyepakati rencana pengujian TBP-2 dan tindak lanjut.

## 3. Keputusan

### 3.1 Peran dan VM kerja

- R1 Arsitek & Integrator: Dendy Zainal Mutaqien (250660121068).
- R2 Penyimpanan & Pemulihan: R. Sangga Buana (250660121021).
- R3 Keamanan: M. Azkal Azkiya (250660121107).
- R4 Kinerja & Memori digabung ke R2 (kelompok tiga orang).
- Seluruh peran memakai VM yang sama, hostname `uas-gateway`.

### 3.2 Arsitektur dan layanan

VM `uas-gateway`: image cloud Debian 12 bookworm, 2 vCPU, 1 GiB RAM (972 MiB
terbaca di guest), swap 0 B, disk qcow2 10 GiB, dijalankan QEMU/KVM dengan
akselerasi `/dev/kvm` di host elementary OS 8 (16 vCPU, 14 GiB RAM). Docker CE dan
Compose dipasang lewat cloud-init. Lima container dalam jaringan bridge Compose:

| Layanan (container) | Image | Batas CPU | Batas memori | Volume / tmpfs | Port |
|---|---|---|---|---|---|
| `tani-broker` | `eclipse-mosquitto:2` | 0,25 | 64 MiB | `broker-data:/mosquitto/data`, `broker-log:/mosquitto/log`, conf ro | 1883 internal |
| `tani-api` | `gateway-tani-api:1` (`python:3.12-slim`) | 0,50 | 128 MiB | `tani-data:/data`, tmpfs `/tmp` 8 MB | 5000 internal |
| `tani-dashboard` | `gateway-tani-dashboard:1` (`nginx:1.27-alpine`) | 0,25 | 64 MiB | tmpfs `/var/cache/nginx` 16 MB, `/var/run` 1 MB, `/var/log/nginx` 4 MB | 8080 → 80 |
| `tani-logger` | `gateway-tani-logger:1` (`python:3.12-slim`) | 0,25 | 64 MiB | tmpfs `/tmp` 8 MB | — |
| `tani-sensor` | `gateway-tani-sensor:1` (`python:3.12-slim`) | 0,25 | 64 MiB | tmpfs `/tmp` 8 MB | — |

Aliran data: `tani-sensor` (12 thread, N01–N12) mem-publish JSON ke
`tani/sensor/<node>` QoS 1 tiap 2 detik → `tani-broker` (Mosquitto 2) →
`tani-logger` berlangganan `tani/sensor/+` lalu HTTP POST `/api/sensor` →
`tani-api` menulis SQLite `/data/tani.db` → `tani-dashboard` (nginx) melayani
`:8080` dan mem-proxy `/api/`. Hanya port 8080 yang dipublikasikan ke host VM
(hostfwd host 28081 → VM 8080).

### 3.3 Sumber daya dan penyimpanan

- Total batas 1,50 CPU dari 2 vCPU dan 384 MiB memori dari 972 MiB RAM guest.
- Root filesystem container `read_only: true`; path yang ditulis memakai tmpfs atau
  volume. Container buatan proyek berjalan sebagai user non-root: UID 10001 (`tani`,
  api), 10002 (`mqttlogger`, logger), 10003 (`nodesensor`, sensor). `TZ=Asia/Jakarta`
  pada api, logger, dan sensor.
- VM memakai satu partisi root ext4 `/dev/vda1` (9,7G, 1,8G terpakai, 7,5G tersedia).
  Tiga volume named: `gateway-tani_tani-data`, `gateway-tani_broker-data`,
  `gateway-tani_broker-log`. Mountpoint tani-data:
  `/var/lib/docker/volumes/gateway-tani_tani-data/_data`.
- Skema SQLite empat tabel: `node` (12 node, zona A–D), `pembacaan` dengan indeks
  `idx_pembacaan_node(id_node, id)`, `aktuator` (8 pompa dan katup), `log_kendali`.
  Saat volume kosong, entrypoint tani-api menjalankan `generate_data.py`: 12 node ×
  288 pembacaan (riwayat 24 jam, interval 5 menit) = 3.456 baris.
- Laju aliran 6 baris/detik (±518.400 baris/hari); rata-rata ±80 byte/baris (462.848
  byte / 5.808 baris) → pertumbuhan ±41 MB/hari, sisa 7,5 GiB cukup ±6 bulan.
- Rencana backup TBP-2: `sqlite3 tani.db ".backup …"` atau `VACUUM INTO`, dikompres
  dan diberi checksum harian, serta snapshot qcow2 (`qemu-img snapshot`). Target
  RPO ≤ 24 jam (≤ 1 jam bila backup per jam) dan RTO ≤ 15 menit.

### 3.4 Elaborasi K-6 (lapisan perangkat)

- Rekomendasi K-6 dipertahankan: Zephyr untuk node sensor baru, FreeRTOS untuk node
  sangat terbatas atau terikat SDK vendor, Linux tertanam untuk gateway.
- Tidak ada papan mikrokontroler fisik, sehingga node disimulasikan container
  `tani-sensor`: 12 thread (N01–N12), masing-masing koneksi MQTT sendiri ke
  `broker:1883`, topik `tani/sensor/<id>`, QoS 1, keepalive 30 detik, payload JSON
  (`node`, `zona`, `suhu`, `kelembapan_udara`, `kelembapan_tanah`, `cahaya`, `waktu_node`).
- Protokol: MQTT publish/subscribe, logger meneruskan lewat HTTP POST `/api/sensor`;
  API melayani `/api/status`, `/api/node`, `/api/data`, `/api/aktuator`.
- Izin: broker masih `allow_anonymous true` dan tanpa ACL topik (utang teknis dari
  audit I-7). Port 1883 dan 5000 tidak dipublikasikan; hanya dashboard 8080.
- Pembaruan: firmware node direncanakan OTA image ganda bertanda tangan dengan
  rollback (misalnya MCUboot); pada simulator, image dibangun ulang dari Dockerfile
  lalu `docker compose up -d sensor` tanpa menyentuh volume.
- Batasan sumber daya: node MCU tanpa MMU, RAM puluhan–ratusan KiB, flash terbatas;
  satu pesan JSON ±150 byte per 2 detik per node (12 node = 6 pesan/detik).

### 3.5 Keamanan

- TBP-1 memakai `allow_anonymous true` pada Mosquitto untuk keperluan integrasi awal.
- Rencana TBP-2 (R3): `allow_anonymous false`, `password_file`, ACL (node hanya publish
  ke topiknya, logger hanya subscribe `tani/sensor/+`), dan TLS port 8883.

### 3.6 Rencana pengujian TBP-2

Delapan skenario pada Tabel 5 dokumen TBP-1: throughput aliran data (12 → 100 node),
batas memori api, batas CPU, persistensi volume (recreate), pemulihan basis data
(restore), broker putus saat node mengirim, keamanan sebelum–sesudah hardening, dan
kinerja API/dashboard. Skenario fungsional diulang tiga kali, uji keamanan sekali;
metrik diambil dari `docker stats`, cgroup v2 (`memory.current`, `memory.events`,
`cpu.stat`), log container, dan kueri SQLite, lalu dirata-rata ke tabel baseline vs
optimasi pada Bab 4.

## 4. Hasil integrasi awal (bukti 18 Desember 2026)

Diambil di VM `uas-gateway` pukul 05:30:36–05:31:11 WIB (Docker 29.10.2, Compose
v5.8.1, kernel 6.1.0-58-cloud-amd64), transkrip di folder `bukti/`:

- 5/5 container Up; 3 berstatus healthy (`tani-api`, `tani-broker`, `tani-dashboard`).
- `docker stats`: tani-sensor 22,3/64 MiB (34,84%, 25 PIDs), tani-logger 13,27/64 MiB
  (20,73%), tani-api 20,29/128 MiB (15,85%), tani-dashboard 7,867/64 MiB (12,29%),
  tani-broker 7,77/64 MiB (12,14%); total ±71,5 MiB dari 384 MiB.
- cgroup v2: `memory.max` tani-api 134.217.728, lainnya 67.108.864; `cpu.max` tani-api
  `50000 100000`, lainnya `25000 100000`.
- `/dev/vda1` ext4 9,7G, 1,8G terpakai (20%); `tani.db` 462.848 byte, UID 10001.
- MQTT: `mosquitto_sub -t 'tani/sensor/#' -C 3` menerima 3 pesan (N02, N04, N01,
  `waktu_node` 2026-12-18T05:30:40); log sensor `terkirim=365 gagal=0`.
- Aliran data: 5.628 → 5.808 baris dalam 30 detik = +180 baris (12 node × 2 detik),
  log logger `terima=570 simpan=570 gagal=0` (kumulatif tiap container).
- HTTP :8080 → 200 OK; `/api/status` host `3c72ed24cf09`, waktu 2026-12-18T05:30:39;
  dashboard nginx/1.27.5 berjudul “Dashboard Smart Farming”.

## 5. Tindak lanjut

| No | Kegiatan | Penanggung jawab | Target | Status |
|---|---|---|---|---|
| 1 | Dokumen TBP-1 (Bab 1–3, maks. 10 halaman) + folder proyek | R1 | sebelum P15 | selesai 18 Des 2026 (10 hlm) |
| 2 | Konfirmasi rapat, paraf, dan tanda tangan notulen | R1, R2, R3 | sebelum unggah TBP-1 | menunggu |
| 3 | Repositori daring dan tautannya | R1 | sebelum TBP-2 | belum dibuat |
| 4 | Autentikasi, ACL, dan TLS MQTT | R3 | TBP-2 | belum |
| 5 | Uji performa baseline vs optimasi dan uji pemulihan (RTO/RPO) | R2 | TBP-2 | belum |
| 6 | Video presentasi draft 10–12 menit di YouTube | R1, R2, R3 | TBP-2 | belum |

## 6. Konfirmasi dan tanda tangan

Dengan menandatangani bagian ini, anggota menyatakan telah membaca dan menyetujui
isi notulen serta pembagian peran di atas.

| Kode | Nama | Tanda tangan | Tanggal |
|---|---|---|---|
| R1 | Dendy Zainal Mutaqien | (menyusul) | (menyusul) |
| R2 | R. Sangga Buana | (menyusul) | (menyusul) |
| R3 | M. Azkal Azkiya | (menyusul) | (menyusul) |

Disusun oleh: Dendy Zainal Mutaqien (R1, notulis), 18 Desember 2026.
