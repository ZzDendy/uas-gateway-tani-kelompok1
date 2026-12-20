# Gateway Tani — Proyek UAS Sistem Operasi Kelas C (Kelompok 1)

Rancang Bangun Gateway IoT Smart Farming Berbasis Linux/RTOS. Gateway IoT lima container
Docker Compose di dalam VM Linux (Debian 12) dengan batas CPU/RAM cgroup v2, root
filesystem read-only, dan volume persisten.

| Peran | Nama | NIM | Tugas |
|---|---|---|---|
| R1 Arsitek & Integrator | Dendy Zainal Mutaqien | 250660121068 | arsitektur, docker-compose, batas sumber daya, integrasi, dokumen |
| R2 Penyimpanan & Pemulihan | R. Sangga Buana | 250660121021 | volume, backup, restore, uji pemulihan |
| R3 Keamanan | M. Azkal Azkiya | 250660121107 | hardening I-7, autentikasi/ACL/TLS MQTT |

Semua peran memakai VM yang sama, hostname `uas-gateway`.
R4 (kinerja & memori) digabung ke R2 dan tidak lagi muncul sebagai baris terpisah.

## Status TBP-1 (18 Desember 2026)

- Dokumen: `dokumen/TBP-1_Rancangan_Integrasi_Awal_Kelompok1.pdf` — 10 halaman termasuk
  sampul (batas maksimum 10). Sumber DOCX dan skrip perakit ada di `dokumen/`.
- Integrasi awal terbukti di VM; 11 transkrip bukti ada di `bukti/` (lihat tabel di bawah).
- Berkas TBP-1 ikut terunggah di folder Drive TBP-2. Unggahan LMS belum ada; video TBP-2
  sudah diunggah ke YouTube pada 19 Desember 2026 (https://youtu.be/1dimblinOpc).

## Status TBP-2 (20 Desember 2026)

- Prototipe lima container berjalan di VM `uas-gateway` (3 healthy, logger dan sensor Up).
- Laporan: `dokumen/TBP-2_Prototipe_Pengujian_Kelompok1.pdf` (36 halaman) dengan
  `TBP-2_Prototipe_Pengujian_Kelompok1.docx` sebagai sumber.
- Salindia: `dokumen/TBP-2_Presentasi_Kelompok1.pptx` dan pratinjau PDF, 12 slide.
- Naskah video: `dokumen/naskah-video-tbp2.pdf` dirakit dari
  `dokumen/naskah-video-tbp2.md` oleh `dokumen/buat_naskah_pdf.py`. Isinya keterangan
  dokumen, cara pakai, intro tiga anggota, anggaran klip intro, status video dasar dan
  video final bersuara, peta waktu 10:35,6, naskah per segmen, dan daftar periksa.
- Video dasar tanpa suara: `dokumen/TBP-2_Video_Dasar_Kelompok1.mp4` — 10:35,6 (635,6 dtk;
  19.068 frame), 1920x1080, 30 fps, H.264 Constrained Baseline yuv420p + AAC stereo senyap,
  `+faststart`, **32.927.965 B (31,4 MiB)**; SHA-256
  `e81cef4196f4d74cbfaa9dbf8484abd6e58a49a59b6e9fef2c297ae732baf64c`. Isinya 12 slide
  diselingi 3 klip terminal VM nyata full-frame tanpa header, footer, label, atau overlay.
  Demo A 1:53,0–2:22,4; Demo B 8:31,2–9:04,9; Demo C 9:53,9–10:35,6 (diperpanjang 5 dtk
  freeze di akhir). Klip Demo A/B/C direkam ulang 19 Desember 2026 pukul 23.54–23.58 WIB;
  `date` di terminal menampilkan 2026-12-19, sedangkan data uji laporan bertanggal
  18 Desember 2026. Intro 22,700 dtk diletakkan di depan video dasar, jadi final 10:58,3
  dan masih di bawah 12:00.
- Video final bersuara: `dokumen/TBP-2_Video_Final_Kelompok1.mp4` — 10:58,3 (658,333 dtk;
  19.750 frame = intro 22,700 + video dasar 635,600), 1920x1080, 30 fps, H.264 Constrained
  Baseline + AAC 48 kHz stereo, **42.811.762 B (40,8 MiB)**, `+faststart`, audio copy;
  SHA-256 `5188db05ecbb7b6d5f4b40ca833775c72ac51a943533429e90a1ce03102c6180`. Klip intro
  `dokumen/TBP-2_Intro_Kelompok1.mp4` 22,700 dtk (681 frame), 794.288 B, kartu R1/R2/R3
  mengikuti suara; masuk target 22–25 dtk. Narasi `dokumen/TBP-2_Narasi_Kelompok1.wav`
  635,600 dtk, 48 kHz stereo, `pcm_s16le`, loudnorm `I=-16:TP=-1.5:LRA=11`,
  122.035.278 B.
- Komposisi suara 78 bagian = 78 audio (45 rekaman asli + 33 klon sintetis), 0 bagian
  TTS/edge-tts. Audio: 20 rekaman asli Dendy untuk s2/s3/s4/s8 (Meeting 15–18, versi
  ringkas/parafrase) + 9 klon Dendy untuk `intro_01`, `intro_04`, `s1_01`, `s1_04`,
  `s9_01`–`s9_04`, `s9_07` (Cartesia TTS `sonic-3.6`, voice `Dendy`
  `4befbd27-af71-42b5-a6e9-05f73e9511b3`); 25 rekaman asli Azkal untuk s6/s7 (pesan
  suara WhatsApp) + 4 klon Azkal untuk `intro_03`, `s1_03`, `s1_05`, `s9_06` (Pocket TTS
  Indonesian); dan 20 suara SINTETIS clone Sangga untuk intro/s1/s5/s6/s9 (Pocket TTS
  Indonesian `anak10thn/pocket-tts-indonesian`, berdasarkan Kyutai Pocket TTS, CC-BY-4.0;
  `s9_05` memakai hasil perbaikan eos). Bukan seluruhnya rekaman asli. 13 bagian edge-tts
  sebelumnya sudah diganti seluruhnya. Asal-usul dan atribusi: `dokumen/suara/SUMBER.md`.
- Naskah: `dokumen/dubbing-tbp2.json` + `dokumen/dubbing-tbp2.md`, waktu segmen
  `dokumen/dubbing-tbp2.waktu.json`, laporan build `dokumen/dubbing-tbp2.laporan.json`,
  pembangun `dokumen/buat_dubbing_tbp2.py` (`--naskah PATH --keluaran DIR`; field `"audio"`
  per bagian dipakai langsung tanpa mengubah teks naskah). Seluruh 78 bagian sudah ber-audio
  dan builder tidak memanggil edge-tts untuk naskah TBP-2. Verifikasi build:
  `semua_segmen_muat`, `audio_final_tidak_terpotong`, dan `final_di_bawah_720` semuanya
  true; semua segmen atempo 1,000.
- Bukti mentah: `bukti-tbp2/`. Video final 10:58,3 sudah diunggah ke YouTube pada
  19 Desember 2026 (https://youtu.be/1dimblinOpc) dan tautannya sudah ditempel di sampul
  laporan. Subtitle SRT Bahasa Indonesia: `dokumen/TBP-2_Subtitle_Kelompok1.srt` (78 cue).
  Unggahan LMS, notulen final, dan lembar kontribusi bertanda tangan belum ada.
  Riwayat unggahan Drive 19 Desember 2026 malam: 111 berkas, 204.376.856 B (194,9 MiB),
  MD5 111/111 cocok (arsip sebelum build final 10:58,3 + demo full-frame + laporan
  terbaru; rincian di bagian Status unggahan dan luaran).

## Status artikel ilmiah UAS (20 Desember 2026)

- Artikel: `dokumen/Artikel_Ilmiah_UAS_Kelompok1.docx` dan PDF **10 halaman A4** (batas
  6–10), 1 kolom, margin 2,5 cm, Times New Roman 11 pt, spasi 1,15, judul 16 pt tebal.
  Judul "Rancang Bangun Gateway IoT Hemat Sumber Daya dan Tahan Gangguan untuk Irigasi
  Pintar"; penulis Dendy Zainal Mutaqien (250660121068), R. Sangga Buana (250660121021),
  M. Azkal Azkiya (250660121107), Program Studi Informatika, Universitas Sebelas April.
  Email/kontak tidak dicantumkan karena belum ada data resmi.
- Struktur IMRaD: Abstrak 216 kata + 5 kata kunci (`cgroup v2; Docker Compose; gateway
  IoT; MQTT TLS; SQLite WAL`), 1. Pendahuluan, 2. Metode (2.1–2.3), 3. Hasil (3.1–3.4),
  4. Pembahasan (4.1–4.2), 5. Kesimpulan, Pernyataan Penggunaan AI Generatif (GPT-6.3
  Astra (OpenAI); angka diverifikasi terhadap `bukti-tbp2/` dan laporan TBP-2), dan
  Daftar Pustaka 21 entri bergaya IEEE `[1]`–`[21]` sesuai urutan kemunculan pertama.
- Isi: 7 tabel bergaris (judul di atas) dan 2 gambar (`arsitektur-tbp2.png`,
  `kinerja-tbp2.png`; keterangan "data pengujian, 2026"), semuanya dirujuk di teks.
  Angka dibaca dari `bukti-tbp2/ringkasan-kinerja.json`, `memori-vm.txt`,
  `pemulihan-1..3.txt`, `persistensi.txt`, dan `ebpf-tren.txt` dengan assertion di
  `dokumen/buat_artikel_uas.py`; daftar pustaka = 21 entri laporan TBP-2.
- Verifikasi 20 Desember 2026: `pdfinfo` 10 halaman A4; `pdftotext` memuat semua bagian,
  abstrak 216 kata, 21/21 sitasi ada di daftar pustaka dan sebaliknya, tidak ada
  penanda placeholder; angka utama (49,34→49,74; 22,60→2,63 GiB/jam; 23,7→13,3 ms; RTO
  18,3 dtk; RPO 43,0 dtk; 55.593 baris; 5/2/1/1 temuan; 144 write eBPF) cocok dengan
  teks laporan TBP-2; `unzip -t` dan python-docx membuka DOCX tanpa error; halaman 10
  berakhir di `[21]`. Font PDF Liberation Serif (metrik setara TNR; TNR tidak terpasang
  di mesin ini).
- Belum: uji similaritas, unggah artikel ke Drive/LMS, repositori daring, dan
  email/kontak penulis. Ketentuan JTINS (bahasa Inggris, 2 kolom, ≥25 pustaka ber-DOI)
  tidak diikuti penuh karena tugas mewajibkan bahasa Indonesia, IMRaD 5 bagian, dan
  daftar pustaka TBP-2; yang diikuti: A4 1 kolom, IEEE numerik, judul tabel di atas,
  keterangan gambar di bawah.

## Status UAS (20 Desember 2026)

- **Repositori daring:** https://github.com/ZzDendy/uas-gateway-tani-kelompok1 (publik,
  branch `main`). Isi: kode (`app/`, `scripts/`, `web/`, `docker/`), `docker-compose.yml`,
  konfigurasi non-rahasia (`conf/*.conf`, `conf/mqtt/acl`, `conf/certs/*.crt`), data
  mentah `bukti/` dan `bukti-tbp2/`, dokumen DOCX/PDF/PPTX, README, notulen, dan lembar
  kontribusi. Tidak di-commit (lihat `.gitignore`): `vm/*.qcow2`, kunci SSH VM,
  `conf/certs/*.key`, `conf/mqtt/*pass*` (termasuk `passwd`), `conf/htpasswd`,
  video/audio (`*.mp4`, `*.wav`, `dokumen/suara/`), `__pycache__/`, dan `vm/seed/*`.
- **Lembar kontribusi & penilaian sejawat (Lampiran B):** tiga berkas terpisah di
  `lembar-kontribusi/` — `Lembar_Kontribusi_R1_Dendy`, `Lembar_Kontribusi_R2_Sangga`,
  `Lembar_Kontribusi_R3_Azkal` (masing-masing DOCX + PDF, 1 halaman A4). Identitas
  pengisi, peran, dan kontribusi utama sudah terisi; kolom skor 1–5, skor rata-rata,
  tanggal pengisian, catatan, dan tanda tangan **kosong untuk diisi manual** oleh
  masing-masing anggota. Dihasilkan `dokumen/buat_lembar_kontribusi.py`.
- **Notulen rapat** (`notulen/notulen-rapat-01.md`) masih draf R1: tanggal, tempat,
  kehadiran, paraf, dan tanda tangan R2/R3 belum diisi (manual).
- **Kredensial lokal** tidak ikut repositori; template `*.example` dan cara membuat
  ulang ada di bagian "Kredensial dan sertifikat lokal". Skrip pengujian memakai sandi
  dashboard demo untuk user `tani` di VM lokal; itu kredensial demo, bukan produksi.

## Struktur folder

```
proyek-uas/
├── docker-compose.yml       lima layanan, TLS 8883, secret, batas CPU/RAM, log dibatasi
├── app/                     api.py, generate_data.py, logger_mqtt.py, sensor_mqtt.py,
│                            backup_db.py, siapkan_node.py
├── conf/                    mosquitto.conf (TLS + auth + ACL), nginx-container.conf, htpasswd, *.example
│   ├── certs/               ca.crt/key, broker.crt/key (CA sendiri untuk uji lokal)
│   └── mqtt/                mqtt_passwd, mqtt_acl, pass sensor & logger
├── docker/                  api/dashboard/logger/sensor .Dockerfile
├── web/                     index.html dashboard
├── scripts/
│   ├── uji_kinerja.sh       beban 50 node; dijalankan DI DALAM VM dari /opt/proyek
│   ├── uji_pemulihan.sh     backup–rusak–restore tiga trial, RTO/RPO, SHA-256
│   ├── uji_persistensi.sh   compose down/up tanpa -v, baris, volume, auth dashboard
│   ├── ukur_memori.sh       cgroup v2 memory.peak, swap.current, oom_kill, free -m
│   ├── ukur_log.sh          ukuran log container + tmpfs, konfigurasi rotasi
│   ├── hardening_vm.sh      UFW, sshd, logrotate; dijalankan dengan sudo
│   ├── audit_keamanan.sh    audit sebelum/sesudah (anonim, TLS, dashboard, container)
│   ├── demo_ebpf.sh         bpftrace sys_enter_write 5 detik
│   ├── rekam_demo_video.sh  demo terminal aman; transkrip untuk video
│   ├── uji_integrasi.sh     perekam bukti TBP-1
│   └── simulasi_sensor.py   simulator HTTP bawaan starter kit
├── vm/                      provision.sh, jalankan.sh, lanjut.sh, ssh.sh, id_ed25519, qcow2
├── bukti/                   transkrip bukti TBP-1
├── bukti-tbp2/              transkrip TBP-2 + ringkasan-kinerja.json (sumber angka)
├── notulen/                 draf notulen rapat 01
├── lembar-kontribusi/       3 lembar kontribusi & penilaian sejawat (DOCX + PDF, Lampiran B)
└── dokumen/
    ├── buat_gambar.py / buat_gambar_tbp2.py   diagram + render terminal dari transkrip
    ├── report_tbp1.py / report_tbp2.py         perakit DOCX dengan assertion angka
    ├── buat_salindia_tbp2.py                   12 slide (python-pptx)
    ├── buat_video_tbp2.py                      perakit video dasar versi lama (Xvfb/xterm/ffmpeg)
    ├── buat_naskah_pdf.py                      naskah Markdown → PDF (template laporan)
    ├── buat_dubbing_tbp2.py                    perakit audio: 78 audio, intro, narasi
    ├── buat_artikel_uas.py                     artikel ilmiah UAS (IMRaD) dengan assertion angka
    ├── buat_lembar_kontribusi.py               3 lembar kontribusi & penilaian sejawat (Lampiran B)
    ├── gambar/ / gambar-tbp2/                  hasil render
    ├── naskah-video-tbp2.md                    panduan + status video dasar 10:35,6 / final 10:58,3
    ├── naskah-video-tbp2.pdf                   naskah siap cetak
    ├── dubbing-tbp2.json / .md                 naskah dubbing mesin + versi manusia
    ├── dubbing-tbp2.waktu.json                 waktu segmen terdeteksi scene cut
    ├── dubbing-tbp2.laporan.json               laporan build dubbing
    ├── suara/                                  78 WAV sumber + SUMBER.md (asal-usul, lisensi)
    ├── TBP-2_Video_Dasar_Kelompok1.mp4         video dasar senyap 10:35,6 (12 slide + 3 demo)
    ├── TBP-2_Intro_Kelompok1.mp4               klip intro 22,700 dtk (681 frame)
    ├── TBP-2_Video_Final_Kelompok1.mp4         video final bersuara 10:58,3 (intro + video dasar)
    ├── TBP-2_Narasi_Kelompok1.wav              narasi 635,600 dtk, 48 kHz stereo
    ├── TBP-1_Rancangan_Integrasi_Awal_Kelompok1.docx / .pdf
    ├── TBP-2_Prototipe_Pengujian_Kelompok1.docx / .pdf   (36 halaman)
    ├── TBP-2_Presentasi_Kelompok1.pptx / .pdf            (12 slide)
    └── Artikel_Ilmiah_UAS_Kelompok1.docx / .pdf          (10 halaman, IMRaD)
```

## Layanan

| Layanan | Image | CPU | Memori | Volume / tmpfs | Port |
|---|---|---|---|---|---|
| `tani-broker` | `eclipse-mosquitto:2` | 0,25 | 64 MiB | `broker-data:/mosquitto/data`, `broker-log:/mosquitto/log`, `conf/mosquitto.conf:ro`, secret TLS/passwd/acl | 8883 internal (TLS) |
| `tani-api` | `gateway-tani-api:1` | 0,50 | 128 MiB | `tani-data:/data`, tmpfs `/tmp` 8 MB | 5000 internal |
| `tani-dashboard` | `gateway-tani-dashboard:1` | 0,25 | 64 MiB | tmpfs `/var/cache/nginx` 16 MB, `/var/run` 1 MB, `/var/log/nginx` 4 MB | 8080 → 80 |
| `tani-logger` | `gateway-tani-logger:1` | 0,25 | 64 MiB | tmpfs `/tmp` 8 MB | — |
| `tani-sensor` | `gateway-tani-sensor:1` | 0,25 | 64 MiB | tmpfs `/tmp` 8 MB | — |

Aliran data: `tani-sensor` (50 node uji / 12 thread reguler) publish JSON QoS 1 ke broker
MQTT 8883 dengan kredensial `tani/sensor` + ACL dan TLS → `tani-logger` (subscribe
`tani/sensor/+`) menulis batch 25 pesan atau 1000 ms → HTTP POST `/api/sensor/batch` →
`tani-api` (SQLite `/data/tani.db` mode WAL) → `tani-dashboard` (`:8080`, nginx proxy
`/api/`). Semua container `read_only: true` dengan `cap_drop: ALL` dan
`no-new-privileges`; api/logger/sensor memakai UID non-root dan `TZ=Asia/Jakarta`.

Konfigurasi keamanan yang berlaku setelah TBP-2:

- `mosquitto.conf`: `listener 8883`, `tls_version tlsv1.2`, `allow_anonymous false`,
  `password_file` + `acl_file`, `per_listener_settings true`, log error/warning/notice saja.
- Secret dipasang Compose dari `conf/certs/` dan `conf/mqtt/`; kata sandi tidak ditulis di
  dokumen. **Peringatan:** `conf/certs/broker.key` masih mode 0644 karena bind mount memakai
  izin berkas host. Untuk produksi harus diganti 0600 milik UID broker; jangan diubah
  sebelum broker dipaksa membuka berkasnya.
- Log Docker `json-file` dibatasi `max-size 1m`, `max-file 1` per layanan. Log aplikasi
  API dan logger ditulis ke `/tmp/tani` (tmpfs) dengan rotasi 256 KiB × 2. Access log nginx
  dimatikan. Header versi server masih tampil (F-08 belum ditutup).
- UFW aktif: hanya 22/tcp dan 8080/tcp masuk; SSH key-only, root login ditolak. Broker dan
  API tidak dipublikasikan ke host. `docker compose ps` tetap menampilkan `1883/tcp` karena
  image mengeksposnya; port itu tidak dibuka listener di VM.
- Backup memakai user `tani` ke volume `tani-backup` (UID 10001). `backup_db.py` memakai
  `sqlite3.Connection.backup`, lalu `wal_checkpoint(TRUNCATE)` dan mencetak baris, ukuran,
  durasi, serta SHA-256. Jangan menghapus volume backup tanpa alasan.

## Hasil TBP-2 (18 Desember 2026)

Uji beban 50 node, 60 detik, tiga ulangan tiap kondisi (rata-rata dari
`bukti-tbp2/ringkasan-kinerja.json`):

| Metrik | Baseline (MQTT 1883 polos) | Optimasi (TLS 8883 + auth + batch) | Selisih |
|---|---:|---:|---:|
| Throughput | 49,34 pesan/detik | 49,74 pesan/detik | +0,8% |
| Pesan hilang | 0% | 0% | 0 poin |
| Tulis disk per jendela 60 detik | 391,49 MiB | 45,08 MiB | −88,5% |
| Tulis disk per jam (ekstrapolasi) | 22,60 GiB | 2,63 GiB | −88,4% |
| Latensi rata-rata | 23,7 ms | 13,3 ms | −43,9% |
| Latensi maksimum | 342,3 ms | 18,1 ms | −94,7% |

Puncak cgroup v2: API 53,90 MiB dari 128; logger 31,45 dari 64; sensor 30,57 dari 64;
broker 20,12 dari 64; dashboard 14,92 dari 64. `memory.swap.current = 0`,
`oom_kill = 0`, swap VM 0. Log container terbesar 157.328 B (broker).

Pemulihan tiga trial: RPO 43,047 s, RTO 18,255 s (rata-rata), SHA-256 backup cocok,
HTTP 200, 36 baris baru setelah restore. Persistensi: 55.593 → 55.593 baris, 4 volume
tetap, dashboard tanpa kredensial 401, dengan kredensial 200. Hardening I-7: 5 tuntas,
2 sebagian, 1 belum ditutup (F-08), 1 tidak dapat dimitigasi di VM (F-06 Secure Boot).

Perbandingan ini multi-variabel (TLS, ACL, auth, batch, WAL, dan batas log berubah
bersamaan), jadi selisihnya adalah gabungan perubahan, bukan efek satu flag.

### Ulangi pengujian

Di dalam VM, dari `/opt/proyek`. Salin dulu skrip terbaru dari host ke VM bila berubah
(`scp -P 2223 scripts/*.sh dendy@127.0.0.1:/opt/proyek/scripts/`).

```bash
sudo bash scripts/hardening_vm.sh              # UFW + sshd + logrotate (sekali jalan)
sudo bash scripts/audit_keamanan.sh sebelum    # audit sebelum perubahan
sudo bash scripts/audit_keamanan.sh sesudah    # audit setelah perubahan
sudo bash scripts/uji_kinerja.sh baseline 1 50 60 1 plaintext
sudo bash scripts/uji_kinerja.sh optimasi 1 50 60 1 tls
sudo bash scripts/ukur_memori.sh
sudo bash scripts/ukur_log.sh
sudo bash scripts/uji_pemulihan.sh             # 3 trial; jangan hapus volume backup
sudo bash scripts/uji_persistensi.sh
sudo bash scripts/demo_ebpf.sh                 # opsional, perlu bpftrace
```

Setelah itu tarik `bukti-tbp2/*.txt` ke host dan rebuild dokumen (lihat bawah).

## Kredensial dan sertifikat lokal (tidak di-commit)

Berkas rahasia tidak ikut repositori: `conf/certs/*.key`, `conf/mqtt/passwd`,
`conf/mqtt/*.pass`, dan `conf/htpasswd`. Template tersedia di `conf/mqtt/*.example`
dan `conf/htpasswd.example`. Dari akar `proyek-uas`, buat ulang sebelum
`docker compose up`:

```bash
# 1) Sertifikat CA + broker (TLS 8883); conf/certs/san.cnf sudah ada di repo
openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj "/CN=Gateway Tani CA/O=Kelompok 1" \
  -keyout conf/certs/ca.key -out conf/certs/ca.crt
openssl req -newkey rsa:2048 -nodes -subj "/CN=broker/O=Kelompok 1" \
  -keyout conf/certs/broker.key -out conf/certs/broker.csr
openssl x509 -req -in conf/certs/broker.csr -CA conf/certs/ca.crt -CAkey conf/certs/ca.key \
  -CAcreateserial -days 3650 -extfile conf/certs/san.cnf -out conf/certs/broker.crt
chmod 600 conf/certs/broker.key conf/certs/ca.key

# 2) Sandi MQTT: tulis sandi ke conf/mqtt/sensor.pass dan conf/mqtt/logger.pass,
#    lalu hash ke conf/mqtt/passwd (mosquitto_passwd dari paket mosquitto-clients)
cp conf/mqtt/sensor.pass.example conf/mqtt/sensor.pass   # lalu ganti isinya
cp conf/mqtt/logger.pass.example conf/mqtt/logger.pass   # lalu ganti isinya
mosquitto_passwd -c -b conf/mqtt/passwd sensor "$(cat conf/mqtt/sensor.pass)"
mosquitto_passwd -b conf/mqtt/passwd logger "$(cat conf/mqtt/logger.pass)"

# 3) Basic auth dashboard (user tani); perintah meminta sandi baru
printf 'tani:%s\n' "$(openssl passwd -apr1)" > conf/htpasswd
```

Skrip pengujian (`scripts/`) memakai sandi dashboard demo untuk user `tani`; bila sandi
`conf/htpasswd` diganti, sesuaikan skrip atau pakai sandi yang sama. Jangan memakai
kredensial demo di luar VM. Sebelum commit, cek tidak ada berkas > 10 MB:
`find . -path ./.git -prune -o -type f -size +10M -print`.

## Menjalankan VM dan stack

Prasyarat: `/dev/kvm` aktif, `qemu-system-x86_64`, `qemu-img`, `ssh`/`scp`, `curl`.
Image dasar cloud Debian 12 untuk `provision.sh` ada di
`~/.cache/tk5/debian-12-genericcloud-amd64.qcow2`.

```bash
cd ~/Documents/Tugas/SO/proyek-uas

# 1) nyalakan VM yang sudah terpasang (background, pidfile vm/qemu.pid)
vm/jalankan.sh

# 2) tunggu boot lalu cek container (restart: unless-stopped membuat stack hidup lagi)
vm/ssh.sh 'hostname; date -Is'
vm/ssh.sh 'cd /opt/proyek && sudo docker compose ps'

# 3) akses dari host: dashboard dan API lewat hostfwd 28081 -> VM 8080
curl -s http://127.0.0.1:28081/api/status

# 4) matikan VM dengan bersih
vm/ssh.sh 'sudo poweroff'
```

- `vm/provision.sh` membangun ulang VM dari nol: `rm -f vm/uas-gateway.qcow2`, buat ulang
  qcow2 10 GiB, cloud-init memasang Docker CE + Compose dari repo stable Docker (versi terpasang
  saat provisioning: 29.10.2 dan v5.8.1) lewat seed HTTP lokal port 8010, salin proyek ke `/opt/proyek`, `docker compose up -d --build`, jalankan
  `scripts/uji_integrasi.sh`, tarik `bukti/`, lalu matikan VM. Jalankan hanya bila ingin
  mulai dari disk kosong; perintah ini destruktif terhadap qcow2.
- `vm/lanjut.sh` menyalin ulang folder proyek dari host ke `/opt/proyek` (tanpa `vm/`,
  `bukti/`, `dokumen/`, `notulen/`) lalu `docker compose up -d --build`.
- `vm/ssh.sh` memakai kunci `vm/id_ed25519`; hostfwd: SSH `127.0.0.1:2223`, dashboard
  `127.0.0.1:28081`.
- Catatan shell: perintah panjang lewat ssh sebaiknya dijalankan detached (`setsid`) dan
  dipantau dari log, karena sesi tool dapat terputus setelah ±40–70 detik.

### Mengambil ulang bukti

Di dalam VM, dari folder proyek (mis. `/opt/proyek`):

```bash
sudo bash scripts/uji_integrasi.sh        # menulis /opt/proyek/bukti/00..09*.txt
```

Skrip memuat perintah dan keluarannya ke `bukti/*.txt`; `00-ringkasan.txt` dihitung di
akhir. Setelah itu salin `bukti/*.txt` ke host (mis. lewat `scp -P 2223`). Bukti yang
sekarang ada diambil 18 Desember 2026 pukul 05:30:36–05:31:11 WIB; `02b` diambil
terpisah sekitar pukul 05:35 WIB sehingga `00-ringkasan.txt` menyebut “berkas bukti: 10”.

## Daftar bukti (`bukti/`)

| Berkas | Isi |
|---|---|
| `00-ringkasan.txt` | ringkasan: host, waktu, 5 container, 5.808 baris, selisih 180/30 dtk |
| `01-host.txt` | `hostname`, `date -Is`, os-release, `uname -r`, `nproc`, `free -h`, versi Docker/Compose |
| `02-compose-ps.txt` | `docker compose ps` dan `ps -a` (status health) |
| `02b-compose-ps-ringkas.txt` | `docker compose ps` format tabel Name/Image/Status/Ports |
| `03-docker-stats.txt` | `docker stats --no-stream` dan `docker images` |
| `04-penyimpanan.txt` | `df -hT`, `df -hT /var/lib/docker`, `docker volume ls`/`inspect`, `findmnt`, `ls -l tani.db` |
| `05-api.txt` | `curl /api/status`, `/api/node`, HEAD dashboard, `<title>` |
| `06-mqtt.txt` | `mosquitto_sub -t 'tani/sensor/#' -C 3` (3 pesan), log sensor dan logger |
| `07-aliran-data.txt` | jumlah baris `pembacaan` sebelum → sesudah 30 dtk (+180) dan log logger |
| `08-compose-config.txt` | `docker compose config` (konfigurasi efektif) |
| `09-cgroup.txt` | `memory.max` dan `cpu.max` cgroup v2 tiap container |

## Daftar bukti TBP-2 (`bukti-tbp2/`)

Sumber angka utama adalah `ringkasan-kinerja.json`; tabel dan narasi laporan dibangun
dari berkas ini oleh `dokumen/report_tbp2.py` dengan assertion. Transkrip mentah:

| Berkas | Isi |
|---|---|
| `kinerja-baseline-1..3.txt` | tiga ulangan beban 50 node, MQTT 1883 polos |
| `kinerja-optimasi-1..3.txt` | tiga ulangan beban 50 node, TLS 8883 + auth + batch |
| `memori-vm.txt` | free -m, swap, cgroup v2 memory.peak/swap.current/oom_kill |
| `log-disk.txt` | ukuran log container, log tmpfs, rotasi json-file |
| `pemulihan-1..3.txt` | RPO/RTO tiga trial, row count, SHA-256, HTTP 200 |
| `persistensi.txt` | compose down/up tanpa -v, 55.593 baris, 4 volume, auth 401/200 |
| `keamanan-sebelum.txt`, `keamanan-sesudah.txt` | audit I-7 sebelum/sesudah hardening |
| `hardening-vm.txt` | transkrip perintah UFW, sshd, container, MQTT, dashboard |
| `ebpf-tren.txt` | demo bpftrace 5 detik, write syscall per proses |
| `ringkasan-kinerja.json` | agregasi tiga ulangan baseline dan optimasi |

## Membangun ulang dokumen

```bash
cd ~/Documents/Tugas/SO/proyek-uas
VENV=~/Documents/Tugas/SO/.venv
$VENV/bin/python dokumen/buat_gambar.py     # arsitektur.png + render terminal dari bukti
$VENV/bin/python dokumen/report_tbp1.py     # DOCX; angka dibaca dari bukti/*.txt dengan assertion
soffice --headless --convert-to pdf --outdir dokumen dokumen/TBP-1_Rancangan_Integrasi_Awal_Kelompok1.docx
pdfinfo dokumen/TBP-1_Rancangan_Integrasi_Awal_Kelompok1.pdf | grep Pages   # harus 10
```

```bash
# TBP-2: butuh python-docx (venv), PIL, matplotlib; salindia butuh python-pptx.
$VENV/bin/python dokumen/buat_gambar_tbp2.py     # gambar dari bukti-tbp2/*.txt
$VENV/bin/python dokumen/report_tbp2.py          # DOCX Bab 1-6 + lampiran
soffice --headless --convert-to pdf --outdir dokumen dokumen/TBP-2_Prototipe_Pengujian_Kelompok1.docx
pdfinfo dokumen/TBP-2_Prototipe_Pengujian_Kelompok1.pdf | grep Pages   # 34

/tmp/pptx-venv/bin/python dokumen/buat_salindia_tbp2.py
soffice --headless --convert-to pdf --outdir dokumen dokumen/TBP-2_Presentasi_Kelompok1.pptx
pdfinfo dokumen/TBP-2_Presentasi_Kelompok1.pdf | grep Pages   # 12
```

```bash
# Video dasar TBP-2: buat_video_tbp2.py adalah perakit versi lama.
# Versi 10:35,6 dirakit ulang 19 Desember 2026 dari 3 klip demo lama + 12 slide PDF
# dengan skrip sementara /tmp/voice-clone/build-video-ulang/bangun_video_ulang.py.
# Jangan jalankan buat_video_tbp2.py untuk menghasilkan ulang versi 10:35,6 tanpa
# menyesuaikan konstanta waktunya.
ffprobe -v error -show_entries format=duration -of default=nw=1:nk=1 \
  dokumen/TBP-2_Video_Dasar_Kelompok1.mp4   # 635.6
```

```bash
# Naskah video → PDF: butuh python-docx (venv), soffice, ffprobe, poppler-utils.
# Assertion memeriksa durasi dan format video dasar sebelum PDF dirakit.
$VENV/bin/python dokumen/buat_naskah_pdf.py
pdfinfo dokumen/naskah-video-tbp2.pdf | grep Pages   # 10
```

```bash
# Artikel ilmiah UAS (IMRaD, 6–10 hlm): butuh python-docx (venv) dan gambar TBP-2.
# Angka dibaca dari bukti-tbp2/ dengan assertion; 7 tabel, 2 gambar, 21 rujukan IEEE.
$VENV/bin/python dokumen/buat_artikel_uas.py
soffice --headless --convert-to pdf --outdir dokumen dokumen/Artikel_Ilmiah_UAS_Kelompok1.docx
pdfinfo dokumen/Artikel_Ilmiah_UAS_Kelompok1.pdf | grep Pages   # harus 10
```

```bash
# Lembar kontribusi & penilaian sejawat (Lampiran B): 3 DOCX + PDF, 1 halaman A4.
$VENV/bin/python dokumen/buat_lembar_kontribusi.py
soffice --headless --convert-to pdf --outdir lembar-kontribusi \
  lembar-kontribusi/Lembar_Kontribusi_R1_Dendy.docx \
  lembar-kontribusi/Lembar_Kontribusi_R2_Sangga.docx \
  lembar-kontribusi/Lembar_Kontribusi_R3_Azkal.docx
```

`report_tbp1.py` gagal (AssertionError) bila isi `bukti/` tidak cocok dengan asumsi angka
di dokumen, sehingga tabel dan narasi tidak bisa menyimpang dari transkrip. Perlakuan
yang sama berlaku untuk `report_tbp2.py` terhadap `bukti-tbp2/` dan untuk
`buat_artikel_uas.py` terhadap `bukti-tbp2/`.

**Catatan gambar bukti.** VM berjalan tanpa lingkungan desktop. Gambar TBP-1 dan TBP-2
adalah render terminal (PIL) dari transkrip `bukti/*.txt` dan `bukti-tbp2/*.txt`, bukan
tangkapan layar desktop. Gambar hardening TBP-2 memakai potongan transkrip yang benar-benar
ada di `bukti-tbp2/keamanan-*.txt`. Hal ini dinyatakan di laporan.

Video dasar dan final TBP-2 memakai rekaman terminal full-frame asli untuk Demo A/B/C:
terminal direkam lewat Xvfb + xterm + ffmpeg `x11grab` dari sesi SSH nyata ke VM
`uas-gateway`, tanpa header, footer, label, maupun overlay. Klip demo direkam ulang
19 Desember 2026 pukul 23.54–23.58 WIB dan ditanam ke video dasar/final dengan audio
tetap; `date` di dalam terminal menampilkan 2026-12-19, sedangkan data uji laporan
bertanggal 18 Desember 2026. Transkrip demo lama tetap ada di
`bukti-tbp2/demo-video.txt` (mentah: `demo-video.typescript`).

## Status unggahan dan luaran

**Status per 20 Desember 2026:** video final TBP-2 sudah diunggah ke YouTube 19 Desember
2026 (https://youtu.be/1dimblinOpc). Unggahan Google Drive terakhir 19 Desember 2026
malam, sebelum build final 10:58,3 dengan demo full-frame dan laporan terbaru; build
final + laporan terbaru belum diunggah ulang ke Drive. Unggahan LMS belum dilakukan.

**Riwayat unggahan Drive 19 Desember 2026 (arsip; belum memuat build final 10:58,3 +
demo full-frame + laporan 20 Desember 2026):**

- Google Drive `gdrive:Tugas/SO/UAS/TBP-2-Gateway-Tani` saat unggahan terakhir
  19 Desember 2026 berisi 111 berkas / 204.376.856 B (194,9 MiB). MD5 111/111 cocok
  antara remote dan lokal; `rclone size` remote (204.376.856 B) sama dengan jumlah byte
  lokal yang dipetakan saat itu.
- 12 berkas build yang diunggah 19 Desember 2026 sebelum penggantian dubbing adalah
  `TBP-2_Video_Final_Kelompok1.mp4` (saat itu 10:58,7, 19.633.554 B),
  `TBP-2_Video_Dasar_Kelompok1.mp4` (635,6 dtk, 9.232.112 B saat itu),
  `TBP-2_Intro_Kelompok1.mp4`, `TBP-2_Narasi_Kelompok1.wav`, laporan
  `TBP-2_Prototipe_Pengujian_Kelompok1.docx`/`.pdf`, `naskah-video-tbp2.md`/`.pdf`, dan
  `dubbing-tbp2.json`/`.md`/`.waktu.json`/`.laporan.json`. Build dubbing 19 Desember 2026
  23:33 WIB (10:58,3; 78 audio non-TTS) dan build final sekarang (42.811.762 B, demo
  full-frame rekam ulang 19 Des 23.54–23.58 WIB, laporan 20 Desember 2026) belum
  diunggah ulang ke Drive.
- 70 berkas waktu unggahan itu: `dokumen/suara/` 66 berkas (65 WAV + `SUMBER.md`) dan
  `dokumen/gambar/` 4 PNG (diagram TBP-1). 29 berkas lama identik (TBP-1 DOCX/PDF,
  salindia TBP-2 `.pptx`/`.pdf`, `gambar/` 6 PNG, `bukti-tbp2/` 19 berkas) tidak diunggah
  ulang. `dokumen/suara/` lokal sekarang berisi 78 WAV + `SUMBER.md`.
- Artefak lain: 6 gambar TBP-2 dari `dokumen/gambar-tbp2/` ada di remote sebagai `gambar/`
  (bukan `dokumen/gambar-tbp2/`); 4 PNG TBP-1 dari `dokumen/gambar/` ada di
  `dokumen/gambar/`. Kuota Drive sesudah unggah: sisa 1,235 GiB (terpakai 2,643 GiB dari
  15 GiB).
- Unggahan LMS belum dilakukan. Skrip `dokumen/*.py`, `dokumen/__pycache__/`, `README.md`
  root, `bukti/`, `notulen/`, dan sumber lain (`scripts/`, `app/`, `conf/`) sengaja belum
  diunggah karena menunggu repositori daring.
- `dokumen/TBP-2_Video_Final_Kelompok1.mp4` lokal adalah video final bersuara 10:58,3
  (intro 22,7 dtk + video dasar 635,6 dtk; 658,333 dtk; 19.750 frame), 42.811.762 B
  (40,8 MiB), di bawah batas 12:00; video dasarnya tetap
  `dokumen/TBP-2_Video_Dasar_Kelompok1.mp4` (635,6 dtk; 19.068 frame; 32.927.965 B /
  31,4 MiB). Demo A/B/C adalah rekaman terminal full-frame asli tanpa header, footer,
  label, atau overlay, direkam ulang 19 Desember 2026 23.54–23.58 WIB; `date` di terminal
  menampilkan 2026-12-19, data uji laporan 18 Desember 2026. Suara: 78 audio = 45 rekaman
  asli (20 Dendy + 25 Azkal) + 33 klon sintetis (9 Dendy Cartesia, 4 Azkal Pocket TTS,
  20 Sangga Pocket TTS); 0 edge-tts. Jadi bukan seluruhnya rekaman asli. Video final
  sudah diunggah ke YouTube 19 Desember 2026 (https://youtu.be/1dimblinOpc) dan tautannya
  sudah di sampul laporan; unggahan LMS belum dilakukan.
- Repositori daring sudah dibuat 20 Desember 2026
  (https://github.com/ZzDendy/uas-gateway-tani-kelompok1). Lembar kontribusi tersedia di
  `lembar-kontribusi/` (3 DOCX + 3 PDF) tetapi skor dan tanda tangan belum diisi; notulen
  final belum ada. Sampul dokumen lama masih menyebut folder lokal `proyek-uas/`.
- Riwayat unggahan 19 Desember 2026 di atas terjadi sebelum commit/push pertama. Jangan
  mengklaim unggahan LMS, notulen, atau tanda tangan selesai sebelum benar-benar ada.

## Catatan terbuka

- Notulen rapat (`notulen/notulen-rapat-01.md`) masih draf R1: tanggal, tempat, kehadiran,
  paraf, dan tanda tangan R2/R3 belum ada. Jangan dikumpulkan sebelum dikonfirmasi.
- `conf/certs/broker.key` tetap 0644 karena bind mount Compose. Perbaikan izin untuk
  produksi belum diterapkan.
- Dashboard masih HTTP. F-08 (header versi server) dan F-09 (rate limit/IDS) belum tuntas;
  F-06 Secure Boot tidak dapat diuji di VM SeaBIOS. Backup belum dijadwalkan.
- Repositori daring sudah dibuat 20 Desember 2026
  (https://github.com/ZzDendy/uas-gateway-tani-kelompok1). Sampul dokumen yang masih
  menulis “folder lokal proyek-uas/ (repositori daring belum dibuat)” perlu disesuaikan
  bila dokumen dirakit ulang.
- Lembar kontribusi (`lembar-kontribusi/`) sudah ada tetapi skor 1–5, tanggal, dan tanda
  tangan setiap anggota belum diisi (manual).
- Video final TBP-2 10:58,3 (42.811.762 B / 40,8 MiB) sudah ada dan sudah diunggah ke
  YouTube 19 Desember 2026 (https://youtu.be/1dimblinOpc), dengan komposisi 78 audio
  (45 rekaman asli + 33 klon sintetis, 0 TTS). Demo A/B/C berupa rekaman terminal
  full-frame asli hasil rekam ulang 19 Desember 2026 23.54–23.58 WIB (`date` terminal
  2026-12-19; data uji 18 Desember 2026). Video versi seluruhnya rekaman asli belum ada
  karena rekaman Dendy/Azkal tidak lengkap dan Sangga memakai clone sintetis.
