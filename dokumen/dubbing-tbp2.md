# Naskah Dubbing Video TBP-2 — Gateway Tani · Kelompok 1

Naskah mesin untuk builder: `dokumen/dubbing-tbp2.json`. Versi manusia ini mengikuti hasil build 19 Desember 2026 23:33 WIB: video dasar 10:35,6 (635,6 dtk) dan video final 10:58,3 (658,333 dtk). Total 78 bagian = 78 audio (45 rekaman asli + 33 klon sintetis), 0 bagian edge-tts. Rincian durasi/posisi bagian terbaru ada di `dubbing-tbp2.laporan.json`; tabel di bawah sudah mengikuti build terbaru. Video final terkini berukuran 42.811.762 B (40,8 MiB) dan video dasar 32.927.965 B (31,4 MiB); Demo A/B/C adalah rekaman terminal full-frame asli tanpa header, footer, label, atau overlay, direkam ulang 19 Desember 2026 pukul 23.54–23.58 WIB (`date` terminal 2026-12-19 vs data uji 18 Desember 2026).

## Ringkasan sumber suara

- **Dendy (R1)**: 20 rekaman asli dari Meeting 15–18 untuk s2/s3/s4/s8. Rekaman ini versi ringkas/parafrase, bukan pembacaan naskah penuh. Teks s2/s3/s4/s8 adalah transkripsi ASR yang dibersihkan ejaannya.
- **Dendy klon (R1)**: 9 bagian (`intro_01`, `intro_04`, `s1_01`, `s1_04`, `s9_01`–`s9_04`, `s9_07`) memakai Cartesia TTS `sonic-3.6` voice `Dendy` ID `4befbd27-af71-42b5-a6e9-05f73e9511b3`; bukan rekaman asli.
- **Azkal (R3)**: 25 rekaman asli dari pesan suara WhatsApp untuk s6/s7.
- **Azkal klon (R3)**: 4 bagian (`intro_03`, `s1_03`, `s1_05`, `s9_06`) memakai klon Pocket TTS Indonesian dari sampel `s7_11.wav`; bukan rekaman asli.
- **Sangga (R2)**: 20 suara SINTETIS clone untuk intro/s1/s5/s6/s9. Clone memakai Pocket TTS Indonesian `anak10thn/pocket-tts-indonesian`, berdasarkan Kyutai Pocket TTS, CC-BY-4.0, dari sampel suara Sangga; `s9_05` memakai hasil perbaikan eos (`eos -4`, `frames_after_eos 10`). Ini bukan rekaman asli.
- Asal-usul, proses pemotongan/penheningan, dan atribusi lengkap: `dokumen/suara/SUMBER.md`.

Seluruh 78 bagian memakai field `audio`; tidak ada edge-tts dan semua segmen memakai atempo 1,000. Build melaporkan `semua_segmen_muat`, `audio_final_tidak_terpotong`, dan `final_di_bawah_720` bernilai true.

## Peta waktu video dasar

| Waktu | Isi |
|---|---|
| 0:00–0:46,5 | Slide 1 |
| 0:46,5–1:31,0 | Slide 2 |
| 1:31,0–1:53,0 | Slide 3 |
| 1:53,0–2:22,4 | Demo A |
| 2:22,4–3:08,9 | Slide 4 |
| 3:08,9–4:33,4 | Slide 5–7 |
| 4:33,4–6:02,9 | Slide 8–9 |
| 6:02,9–8:31,2 | Slide 10–11 |
| 8:31,2–9:04,9 | Demo B |
| 9:04,9–9:53,9 | Slide 12 |
| 9:53,9–10:35,6 | Demo C (5 dtk freeze di akhir) |

Demo A/B/C adalah rekaman terminal full-frame asli tanpa header, footer, label, atau overlay (Xvfb + xterm + ffmpeg `x11grab` via SSH ke `uas-gateway`), direkam ulang 19 Desember 2026 pukul 23.54–23.58 WIB; `date` di terminal menampilkan 2026-12-19, data uji laporan 18 Desember 2026.

## Ringkasan segmen

| Segmen | Jendela (dtk) | Audio (dtk) | Rasio | Sumber | atempo | Muat |
|---|---:|---:|---:|---|---:|---|
| s1 | 0,000–46,500 | 43,400 | 93,33% | klon (Dendy/Azkal/Sangga) | 1,000 | ya |
| s2 | 46,500–91,000 | 39,094 | 87,85% | Dendy rekaman asli | 1,000 | ya |
| s3 | 91,000–142,433 | 45,224 | 87,93% | Dendy rekaman asli | 1,000 | ya |
| s4 | 142,433–188,933 | 41,264 | 88,74% | Dendy rekaman asli | 1,000 | ya |
| s5 | 188,933–273,433 | 74,320 | 87,95% | Sangga sintetis | 1,000 | ya |
| s6 | 273,433–362,933 | 79,642 | 88,99% | campuran | 1,000 | ya |
| s7 | 362,933–544,933 | 161,788 | 88,89% | Azkal rekaman asli | 1,000 | ya |
| s8 | 544,933–593,933 | 43,115 | 87,99% | Dendy rekaman asli | 1,000 | ya |
| s9 | 593,933–635,600 | 39,920 | 95,81% | klon (Dendy/Azkal/Sangga) | 1,000 | ya |

## Bagian yang dihapus dan urutan khusus

| Segmen | Bagian dihapus | Catatan |
|---|---|---|
| s2 | `s2_03`, `s2_04` | Klausa `s2_03` ada di audio `s2_05`. |
| s3 | #7–#10 | Tidak terekam. |
| s4 | `s4_04` | Tidak terekam. |
| s8 | #1–#3, #10 | Tidak terekam. Urutan audio: `s8_04`, `s8_05`, `s8_06`, `s8_07`, `s8_08`, `s8_11`, `s8_09` (bagian #11 sebelum #9). |
| intro/s1/s9 | 4 bagian Azkal | 13 bagian yang dulu memakai edge-tts (9 Dendy, 4 Azkal) sudah diganti klon suara anggota. |

## Catatan ASR yang belum pasti

- `s2_01`: frasa "penyimpanan edge" (ASR: EC/etci/HC).
- `s3_01`: ekor "QEMU atau KVM" (dari "kemu atau kevm").
- `s3_02`: "ACL" (ASR tanpa prompt: HCL/HL).
- `s3_03`: "WAL di volume".
- `s3_04`: "NGINX" berulang 2–3 kali; "basic auth" tidak jelas tanpa prompt.
- `s3_05`: "no-new-privileges" tidak terdengar jelas.
- `s4_02`: "tanpa LT" (kemungkinan gagap).
- `s8_04`: angka "88%" (ASR small 88%, base 80%, naskah lama 88,4%).
- `s8_09`: kata "aplikasi" (ASR small+base; naskah lama "produksi").

## Intro — identitas kelompok

Target 23,0 dtk, maks 29,5 dtk. Hasil: audio 21,505 dtk, video 22,700 dtk, 681 frame; `dalam_target` true. Waktu di tabel relatif terhadap awal audio intro.

| # | Mulai (dtk) | Durasi (dtk) | Pembicara | Suara | Sumber | Teks | Jeda |
|---:|---:|---:|---|---|---|---|---:|
| 1 | 0,15 | 8,27 | Dendy | R1 | klon Cartesia `intro_01.wav` | Saya Dendy, R satu, Arsitek dan Integrator, Kelompok satu, kelas C, Sistem Operasi. | 0,2 |
| 2 | 8,62 | 2,60 | Sangga | R2 | sintetis Sangga `intro_02.wav` | Sangga, R dua, Penyimpanan dan Pemulihan. | 0,2 |
| 3 | 11,41 | 1,72 | Azkal | R3 | klon Pocket `intro_03.wav` | Azkal, R tiga, Keamanan. | 0,2 |
| 4 | 13,34 | 7,82 | Dendy | R1 | klon Cartesia `intro_04.wav` | TBP dua Gateway Tani, di VM U A S gateway, delapan belas Desember dua ribu dua puluh enam. | 0,2 |

## Segmen 1 — Semua (0,000–46,500 dtk)

Jendela 46,500 dtk; audio 43,400 dtk; rasio 93,33%; atempo 1,000; sumber klon (Dendy/Azkal/Sangga).

| # | Mulai (dtk) | Durasi (dtk) | Pembicara | Suara | Sumber | Teks | Jeda |
|---:|---:|---:|---|---|---|---|---:|
| 1 | 0,15 | 9,70 | Dendy | R1 | klon Cartesia `s1_01.wav` | Selamat pagi. Ini paparan TBP dua proyek Gateway Tani, dari Kelompok satu, kelas C, mata kuliah Sistem Operasi. | 0,4 |
| 2 | 10,24 | 5,72 | Sangga | R2 | sintetis Sangga `s1_02.wav` | TBP dua adalah tahap prototipe, pengujian, dan hardening gateway IoT pertanian berbasis Linux. | 0,4 |
| 3 | 16,36 | 6,50 | Azkal | R3 | klon Pocket `s1_03.wav` | Semua pengujian kami jalankan di satu VM dengan hostname U A S gateway, pada delapan belas Desember dua ribu dua puluh enam. | 0,4 |
| 4 | 23,26 | 16,08 | Dendy | R1 | klon Cartesia `s1_04.wav` | Video ini berisi dua belas slide dan tiga klip demo. Kita bahas arsitektur lima container, metode uji lima puluh node, kinerja, memori, pemulihan, persistensi, dan hardening. | 0,4 |
| 5 | 39,74 | 3,31 | Azkal | R3 | klon Pocket `s1_05.wav` | Setiap angka berasal dari transkrip bukti pengujian. | 0,3 |

## Segmen 2 — Dendy (46,500–91,000 dtk)

Jendela 44,500 dtk; audio 39,094 dtk; rasio 87,85%; atempo 1,000; sumber Dendy rekaman asli.

Catatan: Teks bagian mengikuti rekaman asli Dendy (Meeting 15), transkripsi ASR yang dibersihkan ejaannya; bukan naskah lama. s2_03 dan s2_04 tidak terekam dan dihapus (klausa s2_03 ada di audio s2_05). Frasa 'penyimpanan edge' (s2_01) adalah bacaan ASR yang belum pasti.

| # | Mulai (dtk) | Durasi (dtk) | Pembicara | Suara | Sumber | Teks | Jeda |
|---:|---:|---:|---|---|---|---|---:|
| 1 | 0,15 | 8,84 | Dendy | R1 | rekaman asli Dendy `s2_01.wav` | Gateway pertanian menulis data sensor ke disk terus-menerus, sementara penyimpanan edge mudah aus. | 0,3 |
| 2 | 9,29 | 12,44 | Dendy | R1 | rekaman asli Dendy `s2_02.wav` | Memori VM hanya 972 MiB tanpa swap, dan broker awal terbuka tanpa TLS maupun autentikasi. | 0,3 |
| 3 | 22,03 | 16,72 | Dendy | R1 | rekaman asli Dendy `s2_05.wav` | Kami menguji apakah optimasi menurunkan tulis disk tanpa mengorbankan throughput, apakah data selamat saat container dibuat ulang, dan apakah sistem pulih setelah basis data rusak. | 0,3 |

## Segmen 3 — Dendy (91,000–142,433 dtk)

Jendela 51,433 dtk; audio 45,224 dtk; rasio 87,93%; atempo 1,000; sumber Dendy rekaman asli.

Catatan: Teks bagian mengikuti rekaman asli Dendy (Meeting 16), transkripsi ASR yang dibersihkan ejaannya; bukan naskah lama. Bagian #7-#10 tidak terekam dan dihapus. Ekor s3_01 ('QEMU atau KVM') dan pengulangan 'NGINX' di s3_04 adalah bacaan ASR yang belum pasti.

| # | Mulai (dtk) | Durasi (dtk) | Pembicara | Suara | Sumber | Teks | Jeda |
|---:|---:|---:|---|---|---|---|---:|
| 1 | 0,15 | 5,87 | Dendy | R1 | rekaman asli Dendy `s3_01.wav` | Ada 5 container di 1 VM, QEMU atau KVM. | 0,3 |
| 2 | 6,32 | 8,94 | Dendy | R1 | rekaman asli Dendy `s3_02.wav` | Sensor mengirim ke broker lewat TLS 8883 dengan kredensial dan ACL. | 0,3 |
| 3 | 15,56 | 5,90 | Dendy | R1 | rekaman asli Dendy `s3_03.wav` | Logger menyimpan batch ke SQLite, WAL di volume. | 0,3 |
| 4 | 21,76 | 8,44 | Dendy | R1 | rekaman asli Dendy `s3_04.wav` | API menyajikan data dan dashboard NGINX, NGINX, NGINX meminta basic auth. | 0,3 |
| 5 | 30,50 | 6,69 | Dendy | R1 | rekaman asli Dendy `s3_05.wav` | Rootfs read-only, semua capability dilepas, dan hanya dashboard yang terbuka ke host. | 0,3 |
| 6 | 37,49 | 7,38 | Dendy | R1 | rekaman asli Dendy `s3_06.wav` | Isolasi berlapis: VM sebagai batas host, container sebagai pemisah layanannya. | 0,3 |

## Segmen 4 — Dendy (142,433–188,933 dtk)

Jendela 46,500 dtk; audio 41,264 dtk; rasio 88,74%; atempo 1,000; sumber Dendy rekaman asli.

Catatan: Teks bagian mengikuti rekaman asli Dendy (Meeting 17), transkripsi ASR yang dibersihkan ejaannya; bukan naskah lama. s4_04 tidak terekam dan dihapus. 'tanpa LT' di s4_02 adalah pengulangan menurut ASR (belum pasti).

| # | Mulai (dtk) | Durasi (dtk) | Pembicara | Suara | Sumber | Teks | Jeda |
|---:|---:|---:|---|---|---|---|---:|
| 1 | 0,15 | 9,98 | Dendy | R1 | rekaman asli Dendy `s4_01.wav` | Beban 50 node virtual, 1 pesan per detik per node, 60 detik, 3 ulangan tiap kondisi. | 0,3 |
| 2 | 10,44 | 10,16 | Dendy | R1 | rekaman asli Dendy `s4_02.wav` | Baseline MQTT 1883, polos, tanpa LT, tanpa TLS dan autentikasi. | 0,3 |
| 3 | 20,89 | 11,43 | Dendy | R1 | rekaman asli Dendy `s4_03.wav` | Optimasi memakai TLS 8883, ACL, batch 25 pesan atau 1000 ms, WAL dan batas log. | 0,3 |
| 4 | 32,62 | 8,29 | Dendy | R1 | rekaman asli Dendy `s4_05.wav` | Baseline dan optimasi berbeda lebih dari satu variabel, jadi selisih kami bahas sebagai gabungan perubahan. | 0,3 |

## Segmen 5 — Sangga (188,933–273,433 dtk)

Jendela 84,500 dtk; audio 74,320 dtk; rasio 87,95%; atempo 1,000; sumber Sangga sintetis.

| # | Mulai (dtk) | Durasi (dtk) | Pembicara | Suara | Sumber | Teks | Jeda |
|---:|---:|---:|---|---|---|---|---:|
| 1 | 0,15 | 4,28 | Sangga | R2 | sintetis Sangga `s5_01.wav` | Throughput empat puluh sembilan koma tujuh empat pesan per detik, loss nol persen. | 0,3 |
| 2 | 4,73 | 7,80 | Sangga | R2 | sintetis Sangga `s5_02.wav` | Tulis disk per jendela uji turun delapan puluh delapan koma empat persen: tiga ratus sembilan puluh satu koma empat sembilan ke empat puluh lima koma nol delapan mebi byte. | 0,3 |
| 3 | 12,83 | 7,40 | Sangga | R2 | sintetis Sangga `s5_03.wav` | Latensi rata-rata turun dari dua puluh tiga koma tujuh ke tiga belas koma tiga milidetik; maksimum tiga ratus empat puluh dua koma tiga ke delapan belas koma satu. | 0,3 |
| 4 | 20,53 | 4,76 | Sangga | R2 | sintetis Sangga `s5_04.wav` | Median hampir sama: dua belas koma lima lima dan tiga belas koma satu dua milidetik. | 0,3 |
| 5 | 25,59 | 5,08 | Sangga | R2 | sintetis Sangga `s5_05.wav` | Puncak API: lima puluh tiga koma sembilan puluh dari seratus dua puluh delapan mebi byte. | 0,3 |
| 6 | 30,97 | 7,56 | Sangga | R2 | sintetis Sangga `s5_06.wav` | Logger tiga puluh satu koma empat lima dari enam puluh empat, sensor tiga puluh koma lima tujuh, broker dua puluh koma satu dua, dashboard empat belas koma sembilan dua. | 0,3 |
| 7 | 38,83 | 6,28 | Sangga | R2 | sintetis Sangga `s5_07.wav` | Total seratus lima puluh koma sembilan enam dari tiga ratus delapan puluh empat. Cadangan memori nol, oom kill nol. | 0,3 |
| 8 | 45,41 | 4,36 | Sangga | R2 | sintetis Sangga `s5_08.wav` | Tulis disk per jam: dua puluh dua koma enam puluh ke dua koma enam puluh tiga gibi byte. | 0,3 |
| 9 | 50,07 | 7,00 | Sangga | R2 | sintetis Sangga `s5_09.wav` | Log json-file dibatasi satu mebi byte per berkas; access log en jin eks mati; log API dan logger ke tmpfs. | 0,3 |
| 10 | 57,37 | 4,52 | Sangga | R2 | sintetis Sangga `s5_10.wav` | Log terbesar di broker: seratus lima puluh tujuh ribu tiga ratus dua puluh delapan byte. | 0,2 |
| 11 | 62,09 | 3,72 | Sangga | R2 | sintetis Sangga `s5_11.wav` | Header versi server belum disembunyikan, F nol delapan terbuka. | 0,2 |
| 12 | 66,01 | 7,96 | Sangga | R2 | sintetis Sangga `s5_12.wav` | Rotasi log API dan logger dua ratus lima puluh enam kibibyte kali dua di tmpfs. SQLite WAL sinkronus satu mengurangi fsync tanpa kehilangan data. | 0,2 |

## Segmen 6 — Sangga, Azkal (273,433–362,933 dtk)

Jendela 89,500 dtk; audio 79,642 dtk; rasio 88,99%; atempo 1,000; sumber campuran.

Catatan: Slide 8 milik R2 (bagian 1–5, suara sintetis clone Sangga); Slide 9 milik R3 (bagian 6–12, rekaman asli Azkal). Jeda 0,5 dtk setelah bagian 5 sebelum bagian 6.

| # | Mulai (dtk) | Durasi (dtk) | Pembicara | Suara | Sumber | Teks | Jeda |
|---:|---:|---:|---|---|---|---|---:|
| 1 | 0,15 | 5,64 | Sangga | R2 | sintetis Sangga `s6_01.wav` | Tiap trial: backup online, tulis tiga puluh detik, rusak empat ribu sembilan puluh enam byte, restore. | 0,3 |
| 2 | 6,09 | 6,12 | Sangga | R2 | sintetis Sangga `s6_02.wav` | RPO rata-rata empat puluh tiga koma nol empat tujuh detik, RTO rata-rata delapan belas koma dua lima lima detik. | 0,3 |
| 3 | 12,51 | 3,24 | Sangga | R2 | sintetis Sangga `s6_03.wav` | Target RTO lima belas menit, RPO satu jam. Terpenuhi. | 0,3 |
| 4 | 16,05 | 6,04 | Sangga | R2 | sintetis Sangga `s6_04.wav` | Jumlah baris dan SHA dua ratus lima puluh enam cocok. Dashboard balas dua ratus; tiga puluh enam baris baru masuk. | 0,3 |
| 5 | 22,39 | 3,80 | Sangga | R2 | sintetis Sangga `s6_05.wav` | RPO itu mengikuti jendela backup tiga puluh detik, bukan interval produksi. | 0,5 |
| 6 | 26,69 | 4,16 | Azkal | R3 | rekaman asli Azkal `s6_06.wav` | Saya Azkal. Sekarang uji persistensi. | 0,3 |
| 7 | 31,15 | 8,93 | Azkal | R3 | rekaman asli Azkal `s6_07.wav` | Kami menjalankan compose down tanpa opsi v, lalu compose up. Container dibuat ulang, tetapi volume bernama tidak dihapus. | 0,3 |
| 8 | 40,38 | 9,32 | Azkal | R3 | rekaman asli Azkal `s6_08.wav` | Jumlah baris pembacaan sebelum dan sesudah sama: lima puluh lima ribu lima ratus sembilan puluh tiga baris. Selisihnya nol. | 0,3 |
| 9 | 49,99 | 5,69 | Azkal | R3 | rekaman asli Azkal `s6_09.wav` | Keempat volume tetap utuh: tani-data, tani-backup, broker-data, dan broker-log. | 0,3 |
| 10 | 55,98 | 7,71 | Azkal | R3 | rekaman asli Azkal `s6_10.wav` | Dashboard tanpa kredensial menolak dengan empat ratus satu. Dengan kredensial, dashboard menjawab dua ratus. | 0,3 |
| 11 | 63,99 | 9,85 | Azkal | R3 | rekaman asli Azkal `s6_11.wav` | Mode SQLite tetap WAL, sinkronus satu. Sensor membuka dua belas koneksi TLS setelah restart, buffer logger tujuh pesan. | 0,3 |
| 12 | 74,15 | 5,14 | Azkal | R3 | rekaman asli Azkal `s6_12.wav` | Data tetap aman karena volume hidup terpisah dari siklus hidup container. | 0,3 |

## Segmen 7 — Azkal (362,933–544,933 dtk)

Jendela 182,000 dtk; audio 161,788 dtk; rasio 88,89%; atempo 1,000; sumber Azkal rekaman asli.

Catatan: angka bpftrace berubah tiap run. Bagian 9 menyebut angka laporan (52, 48, 24, 11, 9 dari run lain); bagian 18 menyebut angka yang tampil di Demo B (94, 85, 79, 48, 40). Jangan mengklaim salah satunya sebagai angka tetap.

| # | Mulai (dtk) | Durasi (dtk) | Pembicara | Suara | Sumber | Teks | Jeda |
|---:|---:|---:|---|---|---|---|---:|
| 1 | 0,15 | 7,30 | Azkal | R3 | rekaman asli Azkal `s7_01.wav` | Sekarang hardening. Audit I tujuh kami jalankan sebelum dan sesudah perubahan. | 0,3 |
| 2 | 7,75 | 8,56 | Azkal | R3 | rekaman asli Azkal `s7_02.wav` | Hasilnya lima temuan tuntas: F nol satu, F nol tiga, F nol empat, F nol lima, dan F nol tujuh. | 0,3 |
| 3 | 16,61 | 19,53 | Azkal | R3 | rekaman asli Azkal `s7_03.wav` | Akses MQTT anonim ditolak. Dashboard meminta kredensial. Container berjalan non-root, read-only, tanpa capability. Firewall hanya membuka SSH dan dashboard. SSH memakai kunci, tanpa password, dan user keluar dari grup docker. | 0,3 |
| 4 | 36,44 | 16,02 | Azkal | R3 | rekaman asli Azkal `s7_04.wav` | Dua temuan baru sebagian: F nol dua, karena broker sudah TLS tetapi dashboard masih HTTP; dan F nol sembilan, karena log koneksi aktif tetapi belum ada rate limit atau IDS. | 0,3 |
| 5 | 52,76 | 9,94 | Azkal | R3 | rekaman asli Azkal `s7_05.wav` | F nol delapan belum ditutup: header versi server masih tampil. F nol enam, Secure Boot, tidak dapat diuji di VM SeaBIOS. | 0,3 |
| 6 | 63,00 | 2,51 | Azkal | R3 | rekaman asli Azkal `s7_06.wav` | Kami tidak mengklaim semua temuan selesai. | 0,5 |
| 7 | 66,01 | 9,61 | Azkal | R3 | rekaman asli Azkal `s7_07.wav` | Slide sebelas soal observabilitas. Kami memakai bpftrace untuk membaca tracepoint syscall write. | 0,3 |
| 8 | 75,92 | 7,21 | Azkal | R3 | rekaman asli Azkal `s7_08.wav` | Probe berjalan lima detik pada lima container, dan menghitung syscall write per nama proses. | 0,3 |
| 9 | 83,43 | 11,91 | Azkal | R3 | rekaman asli Azkal `s7_09.wav` | Hasil di laporan: python lima puluh dua, mosquitto empat puluh delapan, containerd dua puluh empat, dockerd sebelas, dan containerd shim sembilan. | 0,3 |
| 10 | 95,64 | 8,98 | Azkal | R3 | rekaman asli Azkal `s7_10.wav` | Urutan ini masuk akal: proses Python menulis ke basis data dan log, mosquitto menulis log koneksi, runtime menulis metadata. | 0,3 |
| 11 | 104,93 | 10,18 | Azkal | R3 | rekaman asli Azkal `s7_11.wav` | Ini atribusi awal, bukan sensor produksi. Demo belum memisahkan write ke basis data, log, socket, dan pipe. | 0,5 |
| 12 | 115,61 | 1,62 | Azkal | R3 | rekaman asli Azkal `s7_12.wav` | Kita buktikan di terminal. | 0,3 |
| 13 | 117,53 | 3,97 | Azkal | R3 | rekaman asli Azkal `s7_13.wav` | Dashboard tanpa kredensial menolak: empat ratus satu. | 0,4 |
| 14 | 121,90 | 3,27 | Azkal | R3 | rekaman asli Azkal `s7_14.wav` | Dengan kredensial, diterima: dua ratus. | 0,6 |
| 15 | 125,77 | 8,88 | Azkal | R3 | rekaman asli Azkal `s7_15.wav` | Lalu basis data: jumlah baris delapan puluh tujuh ribu lima ratus empat puluh sembilan, journal mode wal. | 1,0 |
| 16 | 135,66 | 5,34 | Azkal | R3 | rekaman asli Azkal `s7_16.wav` | Terakhir, bpftrace menghitung syscall write per proses. | 0,5 |
| 17 | 141,50 | 4,65 | Azkal | R3 | rekaman asli Azkal `s7_17.wav` | Probe berjalan beberapa detik, lalu dihentikan dengan Ctrl C. | 0,8 |
| 18 | 146,95 | 14,49 | Azkal | R3 | rekaman asli Azkal `s7_18.wav` | Angka berubah tiap run. Di klip ini: python sembilan puluh empat, mosquitto delapan puluh lima, containerd tujuh puluh sembilan, dockerd empat puluh delapan, containerd shim empat puluh. | 0,5 |

## Segmen 8 — Dendy (544,933–593,933 dtk)

Jendela 49,000 dtk; audio 43,115 dtk; rasio 87,99%; atempo 1,000; sumber Dendy rekaman asli.

Catatan: Teks bagian mengikuti rekaman asli Dendy (Meeting 18), transkripsi ASR yang dibersihkan ejaannya; bukan naskah lama. #1-#3 dan #10 tidak terekam dan dihapus; urutan audio: s8_04, s8_05, s8_06, s8_07, s8_08, s8_11, s8_09. Angka '88%' (s8_04) dan kata 'aplikasi' (s8_09) adalah bacaan ASR yang belum pasti.

| # | Mulai (dtk) | Durasi (dtk) | Pembicara | Suara | Sumber | Teks | Jeda |
|---:|---:|---:|---|---|---|---|---:|
| 1 | 0,15 | 6,10 | Dendy | R1 | rekaman asli Dendy `s8_04.wav` | Untuk hasil kami, tulis disk turun 88% tanpa kehilangan pesan. | 0,3 |
| 2 | 6,55 | 1,85 | Dendy | R1 | rekaman asli Dendy `s8_05.wav` | Memori aman tanpa swap. | 0,3 |
| 3 | 8,70 | 2,91 | Dendy | R1 | rekaman asli Dendy `s8_06.wav` | RTO dan RPO jauh di bawah target. | 0,3 |
| 4 | 11,91 | 3,07 | Dendy | R1 | rekaman asli Dendy `s8_07.wav` | Data bertahan setelah container dibuat ulang. | 0,3 |
| 5 | 15,29 | 2,85 | Dendy | R1 | rekaman asli Dendy `s8_08.wav` | Dan 5 temuan keamanan tuntas. | 0,3 |
| 6 | 18,44 | 9,42 | Dendy | R1 | rekaman asli Dendy `s8_11.wav` | Sisanya adalah HTTPS, dashboard dan rate limit. F-08 dan backup terjadwal. | 0,3 |
| 7 | 28,16 | 14,61 | Dendy | R1 | rekaman asli Dendy `s8_09.wav` | Keterbatasan: 1 VM, beban 50 node dan pembandingan multivariabel. Angka juga berlaku untuk lingkungan ini, belum untuk perangkat keras aplikasi. | 0,3 |

## Segmen 9 — Semua (593,933–635,600 dtk)

Jendela 41,667 dtk; audio 39,920 dtk; rasio 95,81%; atempo 1,000; sumber klon (Dendy/Azkal/Sangga).

| # | Mulai (dtk) | Durasi (dtk) | Pembicara | Suara | Sumber | Teks | Jeda |
|---:|---:|---:|---|---|---|---|---:|
| 1 | 0,15 | 6,02 | Dendy | R1 | klon Cartesia `s9_01.wav` | Hostname U A S gateway, delapan belas Desember dua ribu dua puluh enam. | 0,2 |
| 2 | 6,37 | 10,46 | Dendy | R1 | klon Cartesia `s9_02.wav` | Kernel enam titik satu titik nol, varian cloud, arsitektur amd enam puluh empat, memori sembilan ratus tujuh puluh dua. | 0,2 |
| 3 | 17,04 | 8,43 | Dendy | R1 | klon Cartesia `s9_03.wav` | Kelima container berjalan, docker stats di bawah batas, empat volume tetap ada, fire wall aktif. | 0,2 |
| 4 | 25,66 | 4,21 | Dendy | R1 | klon Cartesia `s9_04.wav` | Saya Dendy, R satu, Arsitek dan Integrator. | 0,2 |
| 5 | 30,08 | 3,24 | Sangga | R2 | sintetis Sangga `s9_05.wav` (perbaikan eos) | Saya Sangga, R dua, Penyimpanan dan Pemulihan. | 0,2 |
| 6 | 33,52 | 2,02 | Azkal | R3 | klon Pocket `s9_06.wav` | Saya Azkal, R tiga, Keamanan. | 0,2 |
| 7 | 35,73 | 3,83 | Dendy | R1 | klon Cartesia `s9_07.wav` | Terima kasih. Itu TBP dua Gateway Tani. | 0,2 |

## Verifikasi build

- `semua_segmen_muat`: true
- `semua_audio_selesai_sebelum_batas`: true
- `audio_final_tidak_terpotong`: true
- `final_di_bawah_720`: true
- `peringatan`: kosong
- Final: 658,333 dtk; intro 22,700 dtk; narasi 635,600 dtk.
- Video final sudah diunggah ke YouTube 19 Desember 2026: https://youtu.be/1dimblinOpc.
