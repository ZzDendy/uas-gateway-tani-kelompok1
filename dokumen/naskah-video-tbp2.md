# Naskah Video TBP-2 — Gateway Tani, Kelompok 1

Target durasi 10–12 menit, dibawakan semua anggota. Video final bersuara sudah ada: 10:58,3 (658,333 detik = intro 22,700 + video dasar 635,600), di bawah batas 12:00. Komposisinya 78 bagian = 78 audio (45 rekaman asli + 33 klon sintetis), 0 bagian edge-tts. Audio berisi 20 rekaman asli Dendy (s2/s3/s4/s8) + 9 klon Dendy (intro/s1/s9, Cartesia voice `Dendy`), 25 rekaman asli Azkal (s6/s7) + 4 klon Azkal (intro/s1/s9, Pocket TTS), dan 20 suara SINTETIS clone Sangga (intro/s1/s5/s6/s9, Pocket TTS; `s9_05` perbaikan eos). Jadi video ini tidak seluruhnya rekaman asli anggota. Asal-usul dan atribusi ada di `dokumen/suara/SUMBER.md`. Video final sudah diunggah ke YouTube pada 19 Desember 2026 (https://youtu.be/1dimblinOpc) dan tautannya tercantum di sampul laporan; Drive TBP-2 terakhir diunggah 19 Desember 2026 sebelum build final 10:58,3 + demo full-frame + laporan terbaru, sedangkan unggahan LMS belum dilakukan.

Versi PDF: `dokumen/naskah-video-tbp2.pdf` (dirakit dengan `dokumen/buat_naskah_pdf.py` dari berkas Markdown ini).

Urutan slide mengikuti `dokumen/TBP-2_Presentasi_Kelompok1.pptx` (12 slide).

## Cara pakai naskah ini

- Waktu pada tabel mengacu ke video dasar `TBP-2_Video_Dasar_Kelompok1.mp4` (10:35,6; 635,6 detik), bukan ke jam dinding saat merekam. Klip intro 22,7 detik diletakkan di depannya, jadi final 10:58,3.
- Intro tiga anggota dibacakan di klip intro di atas Slide 1, tanpa klip wajah. Nama dan peran tidak diulang di Segmen 1 karena sudah disebut di intro; masing-masing disebut sekali lagi di Segmen 9.
- Paragraf kutipan yang menjorok adalah narasi yang perlu didubbing. Kalimatnya boleh diubah sedikit asal angkanya tetap sama. Pengecualian: teks s2/s3/s4/s8 adalah transkripsi rekaman asli Dendy, jadi jangan diganti tanpa merekam ulang.
- Baris demo menandai klip terminal yang berjalan di video. Saat dubbing, ikuti isi layar dan jangan menyebut angka yang tidak tampil.
- Daftar periksa di bagian akhir memisahkan yang sudah beres dari yang masih menunggu unggahan atau rekaman.

## Status video dasar (tanpa suara)

`dokumen/TBP-2_Video_Dasar_Kelompok1.mp4` sudah dirender: 10:35,6 (635,6 detik; 19.068 frame), 1920x1080, 30 fps, H.264 Constrained Baseline yuv420p + AAC stereo senyap, `+faststart`, 32.927.965 B (31,4 MiB). Isinya 12 slide dari PDF salindia yang diselingi tiga klip terminal VM nyata full-frame tanpa header, footer, label, atau overlay. Demo A 1:53,0–2:22,4; Demo B 8:31,2–9:04,9; Demo C 9:53,9–10:35,6. Demo C diperpanjang 5 detik freeze di frame akhir agar cukup untuk penutup.

- Klip demo A/B/C direkam ulang dari sesi SSH nyata ke VM `uas-gateway` pada 19 Desember 2026 pukul 23.54–23.58 WIB lewat Xvfb + xterm + ffmpeg `x11grab`, full-frame tanpa header, footer, label, atau overlay. VM tidak punya desktop, jadi ini rekaman terminal sungguhan, bukan tangkapan layar desktop. Karena direkam ulang, perintah `date` di terminal menampilkan 2026-12-19, sedangkan data uji laporan bertanggal 18 Desember 2026.
- Perintah yang tampil hanya perintah baca. Kata sandi dashboard tidak pernah tercetak (ditulis `$DASH_PASS`). Transkrip mentah satu kali jalan ada di `bukti-tbp2/demo-video.typescript`.
- Video dasar 10:35,6 dan video final 10:58,3 memakai 12 slide PDF + tiga klip demo full-frame hasil rekaman ulang 19 Desember 2026 pukul 23.54–23.58 WIB; klip ditanam ke video dasar/final dengan audio copy. Skrip `/tmp/voice-clone/build-video-ulang/bangun_video_ulang.py` dan `dokumen/buat_video_tbp2.py` adalah perakit versi lama, jadi jangan dipakai untuk menghasilkan ulang versi ini tanpa menyesuaikan konstanta waktunya.

Peta waktu video dasar:

| Waktu di video dasar | Isi |
|---|---|
| 0:00–0:46,5 | Slide 1 |
| 0:46,5–1:31,0 | Slide 2 |
| 1:31,0–1:53,0 | Slide 3 |
| 1:53,0–2:22,4 | Demo A: `hostname`, `date -Is`, `compose ps`, `docker inspect` (ro, cap_drop) |
| 2:22,4–3:08,9 | Slide 4 |
| 3:08,9–4:33,4 | Slide 5–7 |
| 4:33,4–6:02,9 | Slide 8–9 |
| 6:02,9–8:31,2 | Slide 10–11 |
| 8:31,2–9:04,9 | Demo B: dashboard 401 → 200, SQLite WAL + jumlah baris, bpftrace |
| 9:04,9–9:53,9 | Slide 12 |
| 9:53,9–10:35,6 | Demo C: `hostname`, `date -Is`, `uname -r`, `free -m`, `compose ps`, `docker stats`, volume, `ufw status`; 5 detik terakhir freeze |

Pembagian segmen dan pembicara:

| Waktu | Slide / demo | Pembicara dan sumber suara | Isi singkat |
|---|---|---|---|
| 0:00–0:46,5 | 1 | Semua: klon Dendy/Azkal + Sangga sintetis | Pembukaan, identitas kelompok, hostname, tanggal |
| 0:46,5–1:31,0 | 2 | R1 Dendy: rekaman asli | Masalah, metrik, pertanyaan riset |
| 1:31,0–2:22,4 | 3 + Demo A | R1 Dendy: rekaman asli | Arsitektur lima container, batas keamanan |
| 2:22,4–3:08,9 | 4 | R1 Dendy: rekaman asli | Metode uji, 50 node, baseline vs optimasi, validitas |
| 3:08,9–4:33,4 | 5–7 | R2 Sangga: sintetis | Kinerja, memori, log dan disk |
| 4:33,4–6:02,9 | 8–9 | R2 Sangga sintetis → R3 Azkal rekaman asli | Pemulihan RTO/RPO, persistensi |
| 6:02,9–9:04,9 | 10–11 + Demo B | R3 Azkal: rekaman asli | Hardening I-7, demo eBPF |
| 9:04,9–9:53,9 | 12 | R1 Dendy: rekaman asli | Kesimpulan, keterbatasan, tindak lanjut |
| 9:53,9–10:35,6 | Demo C | Semua: klon Dendy/Azkal + Sangga sintetis | Demo terminal dan penutup |

## Status video final (bersuara)

Video final bersuara sudah dibangun. Durasi 10:58,3 (658,333 detik = intro 22,700 + video dasar 635,600), di bawah batas 12:00. Ini bukan versi semua rekaman asli: 45 bagian memakai rekaman asli (20 Dendy, 25 Azkal) dan 33 bagian memakai klon sintetis (9 Dendy Cartesia, 4 Azkal Pocket TTS, 20 Sangga Pocket TTS); tidak ada edge-tts.

- `dokumen/TBP-2_Video_Final_Kelompok1.mp4`: 658,333 detik (10:58,3), 19.750 frame, 1920x1080, 30 fps, H.264 Constrained Baseline + AAC 48 kHz stereo, 42.811.762 B (40,8 MiB), `+faststart`, audio copy; demo A/B/C terminal full-frame (rekam ulang 19 Des 2026 23.54–23.58 WIB; `date` terminal 2026-12-19 vs data uji 18 Des 2026).
- `dokumen/TBP-2_Intro_Kelompok1.mp4`: 22,700 detik (681 frame), 1920x1080, 30 fps, H.264 + AAC 48 kHz stereo, 794.288 B. Kartu R1/R2/R3 muncul mengikuti suara; footer "VM uas-gateway - Debian 12 - 18 Desember 2026" dan "lima container - TLS 8883 - cgroup v2". Intro masuk target 22–25 detik.
- `dokumen/TBP-2_Narasi_Kelompok1.wav`: 635,600 detik, 48 kHz stereo, `pcm_s16le`, loudnorm `I=-16:TP=-1.5:LRA=11`, 122.035.278 B.
- Naskah: `dokumen/dubbing-tbp2.json` dan `dokumen/dubbing-tbp2.md`; waktu segmen terdeteksi scene cut di `dokumen/dubbing-tbp2.waktu.json`; laporan build di `dokumen/dubbing-tbp2.laporan.json`.
- Pembangun: `dokumen/buat_dubbing_tbp2.py`, opsi `--naskah PATH --keluaran DIR`. Field `"audio": "path/berkas.wav"` per bagian dipakai langsung tanpa mengubah teks naskah; audio di-resample ke 48 kHz mono, tidak di-stretch, dan build gagal dengan pesan jelas kalau segmen melebihi jendela.
- Bangun ulang dari root proyek: `/home/dendy/Documents/Tugas/SO/.venv/bin/python dokumen/buat_dubbing_tbp2.py` (semua 78 bagian sudah ber-audio, jadi tidak memanggil edge-tts; cache TTS di `/tmp/dubbing-tbp2/cache-tts`).

Komposisi suara 78 bagian:

- 20 rekaman asli Dendy untuk s2/s3/s4/s8. Sumbernya empat file Meeting 15–18 yang ringkas/parafrase, bukan pembacaan naskah penuh. Teks s2/s3/s4/s8 adalah transkripsi ASR yang dibersihkan ejaannya.
- 9 klon Dendy untuk `intro_01`, `intro_04`, `s1_01`, `s1_04`, `s9_01`–`s9_04`, `s9_07` memakai Cartesia TTS `sonic-3.6` voice `Dendy` `4befbd27-af71-42b5-a6e9-05f73e9511b3`; bagian s9 memakai `generation_config.speed=1.15`. Ini klon, bukan rekaman asli.
- 25 rekaman asli Azkal untuk s6/s7 dari pesan suara WhatsApp.
- 4 klon Azkal untuk `intro_03`, `s1_03`, `s1_05`, `s9_06` memakai Pocket TTS Indonesian dari sampel `s7_11.wav`. Ini klon, bukan rekaman asli.
- 20 suara SINTETIS clone Sangga untuk intro/s1/s5/s6/s9. Clone memakai Pocket TTS Indonesian `anak10thn/pocket-tts-indonesian`, berdasarkan Kyutai Pocket TTS, CC-BY-4.0, dari sampel suara Sangga; `s9_05` memakai hasil perbaikan eos (`eos -4`, `frames_after_eos 10`). Ini bukan rekaman asli Sangga.

Verifikasi build: `semua_segmen_muat` true, `audio_final_tidak_terpotong` true, `final_di_bawah_720` true. Semua segmen memakai atempo 1,000; tidak ada audio yang dipercepat. Rincian per bagian ada di `dokumen/dubbing-tbp2.md`.

Video final sudah diunggah ke YouTube pada 19 Desember 2026 (https://youtu.be/1dimblinOpc) dan tautannya sudah ditempel di sampul laporan. Belum dilakukan: unggah ke LMS. Drive TBP-2 terakhir diunggah 19 Desember 2026, sebelum build final 10:58,3 dengan demo full-frame (rekap 19 Des 23.54–23.58 WIB) dan laporan terbaru; build final + laporan terbaru belum diunggah ulang ke Drive.

## Anggaran intro

Intro tiga anggota memakai klip terpisah 22,700 detik, masuk target 22–25 detik dan jauh di bawah maksimum 29,5 detik. Karena klip ini diletakkan di depan video dasar, final menjadi 10:58,3. Kalau intro diubah, durasi final bergeser sebesar selisihnya; tidak ada pemotongan video dasar pada versi ini.

## Intro tiga anggota (klip 22,7 detik, sebelum Slide 1)

Intro tiga anggota tidak perlu klip wajah. Dendy menyebut identitas kelompok, Sangga dan Azkal menyebut nama serta peran, lalu Dendy menutup dengan TBP-2 Gateway Tani, VM `uas-gateway`, dan tanggal 18 Desember 2026.

> Dendy: "Saya Dendy, R satu, Arsitek dan Integrator, Kelompok satu, kelas C, Sistem Operasi."
>
> Sangga: "Sangga, R dua, Penyimpanan dan Pemulihan."
>
> Azkal: "Azkal, R tiga, Keamanan."
>
> Dendy: "TBP dua Gateway Tani, di VM U A S gateway, delapan belas Desember dua ribu dua puluh enam."

Catatan: bagian Dendy memakai klon Cartesia, bagian Azkal memakai klon Pocket TTS, dan bagian Sangga memakai audio sintetis clone Pocket TTS. Kartu nama muncul mengikuti suara.

## Segmen 1 — Pembukaan dan identitas (Semua, 0:00–0:46,5, slide 1)

> Dendy: "Selamat pagi. Ini paparan TBP dua proyek Gateway Tani, dari Kelompok satu, kelas C, mata kuliah Sistem Operasi."
>
> Sangga: "TBP dua adalah tahap prototipe, pengujian, dan hardening gateway IoT pertanian berbasis Linux."
>
> Azkal: "Semua pengujian kami jalankan di satu VM dengan hostname U A S gateway, pada delapan belas Desember dua ribu dua puluh enam."
>
> Dendy: "Video ini berisi dua belas slide dan tiga klip demo. Kita bahas arsitektur lima container, metode uji lima puluh node, kinerja, memori, pemulihan, persistensi, dan hardening."
>
> Azkal: "Setiap angka berasal dari transkrip bukti pengujian."

Sumber: Dendy klon `suara/dendy/s1_01.wav` dan `suara/dendy/s1_04.wav`; Azkal klon `suara/azkal/s1_03.wav` dan `suara/azkal/s1_05.wav`; Sangga audio sintetis `suara/sangga/s1_02.wav`. Nama dan peran tidak diulang di sini karena sudah ada di intro.

## Segmen 2 — Masalah dan tujuan (R1 Dendy, 0:46,5–1:31,0, slide 2)

> "Gateway pertanian menulis data sensor ke disk terus-menerus, sementara penyimpanan edge mudah aus. Memori VM hanya 972 MiB tanpa swap, dan broker awal terbuka tanpa TLS maupun autentikasi. Kami menguji apakah optimasi menurunkan tulis disk tanpa mengorbankan throughput, apakah data selamat saat container dibuat ulang, dan apakah sistem pulih setelah basis data rusak."

Sumber: tiga rekaman asli Dendy (`s2_01`, `s2_02`, `s2_05`). Teks mengikuti transkripsi ASR. Bagian `s2_03` dan `s2_04` tidak terekam dan dihapus; klausa `s2_03` ada di audio `s2_05`. Frasa "penyimpanan edge" adalah bacaan ASR yang belum pasti.

Acuan metrik di laporan: loss 0%, RTO paling lama 15 menit, RPO paling lama 1 jam, dan minimal lima temuan I-7 dimitigasi. Metrik ini tidak semuanya diucapkan di segmen ini.

## Segmen 3 — Arsitektur (R1 Dendy, 1:31,0–2:22,4, slide 3 + Demo A)

> "Ada 5 container di 1 VM, QEMU atau KVM. Sensor mengirim ke broker lewat TLS 8883 dengan kredensial dan ACL. Logger menyimpan batch ke SQLite, WAL di volume. API menyajikan data dan dashboard NGINX, NGINX, NGINX meminta basic auth. Rootfs read-only, semua capability dilepas, dan hanya dashboard yang terbuka ke host. Isolasi berlapis: VM sebagai batas host, container sebagai pemisah layanannya."

Sumber: enam rekaman asli Dendy (`s3_01`–`s3_06`). Teks mengikuti transkripsi ASR. Bagian #7–#10 tidak terekam dan dihapus. Ekor `s3_01` ("QEMU atau KVM") dan pengulangan "NGINX" di `s3_04` adalah bacaan ASR yang belum pasti; "basic auth" juga tidak jelas tanpa prompt. Dengar ulang sebelum dipakai sebagai klaim final.

Demo A (1:53,0–2:22,4): `hostname`, `date -Is`, `sudo docker compose ps` (tiga container healthy), lalu `docker inspect` yang menampilkan `ro=true` dan `cap_drop [ALL]` untuk tiap container. Narasi bisa berhenti sebentar saat tabel `compose ps` tampil.

## Segmen 4 — Metode (R1 Dendy, 2:22,4–3:08,9, slide 4)

> "Beban 50 node virtual, 1 pesan per detik per node, 60 detik, 3 ulangan tiap kondisi. Baseline MQTT 1883, polos, tanpa LT, tanpa TLS dan autentikasi. Optimasi memakai TLS 8883, ACL, batch 25 pesan atau 1000 ms, WAL dan batas log. Baseline dan optimasi berbeda lebih dari satu variabel, jadi selisih kami bahas sebagai gabungan perubahan."

Sumber: empat rekaman asli Dendy (`s4_01`, `s4_02`, `s4_03`, `s4_05`). Teks mengikuti transkripsi ASR. `s4_04` tidak terekam dan dihapus. "tanpa LT" di `s4_02` adalah pengulangan menurut ASR dan belum pasti.

## Segmen 5 — Kinerja, memori, log (R2 Sangga, 3:08,9–4:33,4, slide 5–7)

> "Throughput empat puluh sembilan koma tujuh empat pesan per detik, loss nol persen. Tulis disk per jendela uji turun delapan puluh delapan koma empat persen: tiga ratus sembilan puluh satu koma empat sembilan ke empat puluh lima koma nol delapan mebi byte. Latensi rata-rata turun dari dua puluh tiga koma tujuh ke tiga belas koma tiga milidetik; maksimum tiga ratus empat puluh dua koma tiga ke delapan belas koma satu. Median hampir sama: dua belas koma lima lima dan tiga belas koma satu dua milidetik. Puncak API: lima puluh tiga koma sembilan puluh dari seratus dua puluh delapan mebi byte. Logger tiga puluh satu koma empat lima dari enam puluh empat, sensor tiga puluh koma lima tujuh, broker dua puluh koma satu dua, dashboard empat belas koma sembilan dua. Total seratus lima puluh koma sembilan enam dari tiga ratus delapan puluh empat. Cadangan memori nol, oom kill nol. Tulis disk per jam: dua puluh dua koma enam puluh ke dua koma enam puluh tiga gibi byte. Log json-file dibatasi satu mebi byte per berkas; access log en jin eks mati; log API dan logger ke tmpfs. Log terbesar di broker: seratus lima puluh tujuh ribu tiga ratus dua puluh delapan byte. Header versi server belum disembunyikan, F nol delapan terbuka. Rotasi log API dan logger dua ratus lima puluh enam kibibyte kali dua di tmpfs. SQLite WAL sinkronus satu mengurangi fsync tanpa kehilangan data."

Sumber: 12 audio sintetis clone Sangga (`s5_01`–`s5_12`). Ini bukan rekaman asli Sangga. Angka sama dengan `bukti-tbp2/ringkasan-kinerja.json`: throughput 49,74 pesan/detik; loss 0%; tulis disk per jendela 60 detik 391,49 → 45,08 mebibyte; per jam 22,60 → 2,63 gibibyte (turun 88,4%); latensi rata-rata 23,7 → 13,3 milidetik; maksimum 342,3 → 18,1 milidetik; median 12,55 vs 13,12 milidetik; puncak API 53,90 dari 128; logger 31,45, sensor 30,57, broker 20,12, dashboard 14,92 dari 64; total 150,96 dari 384 mebibyte; swap 0; oom_kill 0; log broker 157.328 byte.

## Segmen 6 — Pemulihan dan persistensi (R2 Sangga sintetis → R3 Azkal rekaman asli, 4:33,4–6:02,9, slide 8–9)

> "Tiap trial: backup online, tulis tiga puluh detik, rusak empat ribu sembilan puluh enam byte, restore. RPO rata-rata empat puluh tiga koma nol empat tujuh detik, RTO rata-rata delapan belas koma dua lima lima detik. Target RTO lima belas menit, RPO satu jam. Terpenuhi. Jumlah baris dan SHA dua ratus lima puluh enam cocok. Dashboard balas dua ratus; tiga puluh enam baris baru masuk. RPO itu mengikuti jendela backup tiga puluh detik, bukan interval produksi."
>
> Azkal: "Saya Azkal. Sekarang uji persistensi. Kami menjalankan compose down tanpa opsi v, lalu compose up. Container dibuat ulang, tetapi volume bernama tidak dihapus. Jumlah baris pembacaan sebelum dan sesudah sama: lima puluh lima ribu lima ratus sembilan puluh tiga baris. Selisihnya nol. Keempat volume tetap utuh: tani-data, tani-backup, broker-data, dan broker-log. Dashboard tanpa kredensial menolak dengan empat ratus satu. Dengan kredensial, dashboard menjawab dua ratus. Mode SQLite tetap WAL, sinkronus satu. Sensor membuka dua belas koneksi TLS setelah restart, buffer logger tujuh pesan. Data tetap aman karena volume hidup terpisah dari siklus hidup container."

Sumber: bagian R2 adalah lima audio sintetis clone Sangga (`s6_01`–`s6_05`); bagian R3 adalah tujuh rekaman asli Azkal (`s6_06`–`s6_12`). Pembagian ini mengikuti footer slide: Slide 8 milik R2, Slide 9 milik R3.

Demo di video dasar tidak melakukan `compose down/up` agar tidak mengganggu layanan. Bukti persistensi ada di laporan dan `bukti-tbp2/persistensi.txt`. Jumlah baris SQLite yang tampil di Demo B adalah angka langsung saat perekaman, jadi bisa berbeda dari 55.593 di laporan.

## Segmen 7 — Hardening dan eBPF (R3 Azkal, 6:02,9–9:04,9, slide 10–11 + Demo B)

> "Sekarang hardening. Audit I tujuh kami jalankan sebelum dan sesudah perubahan. Hasilnya lima temuan tuntas: F nol satu, F nol tiga, F nol empat, F nol lima, dan F nol tujuh. Akses MQTT anonim ditolak. Dashboard meminta kredensial. Container berjalan non-root, read-only, tanpa capability. Firewall hanya membuka SSH dan dashboard. SSH memakai kunci, tanpa password, dan user keluar dari grup docker. Dua temuan baru sebagian: F nol dua, karena broker sudah TLS tetapi dashboard masih HTTP; dan F nol sembilan, karena log koneksi aktif tetapi belum ada rate limit atau IDS. F nol delapan belum ditutup: header versi server masih tampil. F nol enam, Secure Boot, tidak dapat diuji di VM SeaBIOS. Kami tidak mengklaim semua temuan selesai."

> "Slide sebelas soal observabilitas. Kami memakai bpftrace untuk membaca tracepoint syscall write. Probe berjalan lima detik pada lima container, dan menghitung syscall write per nama proses. Hasil di laporan: python lima puluh dua, mosquitto empat puluh delapan, containerd dua puluh empat, dockerd sebelas, dan containerd shim sembilan. Urutan ini masuk akal: proses Python menulis ke basis data dan log, mosquitto menulis log koneksi, runtime menulis metadata. Ini atribusi awal, bukan sensor produksi. Demo belum memisahkan write ke basis data, log, socket, dan pipe."

> "Kita buktikan di terminal. Dashboard tanpa kredensial menolak: empat ratus satu. Dengan kredensial, diterima: dua ratus. Lalu basis data: jumlah baris delapan puluh tujuh ribu lima ratus empat puluh sembilan, journal mode wal. Terakhir, bpftrace menghitung syscall write per proses. Probe berjalan beberapa detik, lalu dihentikan dengan Ctrl C. Angka berubah tiap run. Di klip ini: python sembilan puluh empat, mosquitto delapan puluh lima, containerd tujuh puluh sembilan, dockerd empat puluh delapan, containerd shim empat puluh."

Sumber: 18 rekaman asli Azkal (`s7_01`–`s7_18`). Angka bpftrace berubah tiap run. Angka 52/48/24/11/9 adalah angka laporan dari run lain; angka 94/85/79/48/40 adalah yang tampil di Demo B. Saat dubbing, sebut urutannya atau angka yang tampil di klip, bukan mengklaim angka laporan sebagai satu-satunya kebenaran.

Demo B (8:31,2–9:04,9): dashboard tanpa auth 401 lalu dengan `$DASH_PASS` 200, query SQLite (`journal: wal`), lalu `sudo bpftrace -e 'tracepoint:syscalls:sys_enter_write { @[comm] = count(); }'` dihentikan dengan Ctrl+C.

## Segmen 8 — Kesimpulan (R1 Dendy, 9:04,9–9:53,9, slide 12)

> "Untuk hasil kami, tulis disk turun 88% tanpa kehilangan pesan. Memori aman tanpa swap. RTO dan RPO jauh di bawah target. Data bertahan setelah container dibuat ulang. Dan 5 temuan keamanan tuntas. Sisanya adalah HTTPS, dashboard dan rate limit. F-08 dan backup terjadwal. Keterbatasan: 1 VM, beban 50 node dan pembandingan multivariabel. Angka juga berlaku untuk lingkungan ini, belum untuk perangkat keras aplikasi."

Sumber: tujuh rekaman asli Dendy dengan urutan audio `s8_04`, `s8_05`, `s8_06`, `s8_07`, `s8_08`, `s8_11`, `s8_09` (bagian #11 muncul sebelum #9). Teks mengikuti transkripsi ASR. Bagian #1–#3 dan #10 tidak terekam dan dihapus. Angka "88%" dan kata "aplikasi" adalah bacaan ASR yang belum pasti; naskah lama menulis 88,4% dan "produksi".

## Segmen 9 — Demo dan penutup (Semua, 9:53,9–10:35,6, Demo C)

> Dendy: "Hostname U A S gateway, delapan belas Desember dua ribu dua puluh enam. Kernel enam titik satu titik nol, varian cloud, arsitektur amd enam puluh empat, memori sembilan ratus tujuh puluh dua. Kelima container berjalan, docker stats di bawah batas, empat volume tetap ada, fire wall aktif. Saya Dendy, R satu, Arsitek dan Integrator."
>
> Sangga: "Saya Sangga, R dua, Penyimpanan dan Pemulihan."
>
> Azkal: "Saya Azkal, R tiga, Keamanan."
>
> Dendy: "Terima kasih. Itu TBP dua Gateway Tani."

Sumber: Dendy klon `suara/dendy/s9_01.wav`–`s9_04.wav` dan `s9_07.wav`; Azkal klon `suara/azkal/s9_06.wav`; Sangga audio sintetis `suara/sangga/s9_05.wav`. Demo C menampilkan `hostname`, `date -Is`, `uname -r`, `free -m`, `compose ps`, `docker stats`, empat volume, dan `ufw status`; 5 detik terakhir adalah freeze. Video final sudah diunggah ke YouTube pada 19 Desember 2026 (https://youtu.be/1dimblinOpc); unggahan LMS belum dilakukan.

## Yang perlu ditambahkan pemilik

- Status: video final 10:58,3 sudah diunggah ke YouTube pada 19 Desember 2026 (https://youtu.be/1dimblinOpc); tautan sudah ditempel di sampul laporan. Durasi sudah dalam rentang 10:00–12:00.
- Unggah artifact build terbaru (video final 42.811.762 B + demo full-frame, video dasar 32.927.965 B, intro, narasi, naskah dubbing, waktu, laporan) ke Drive dan LMS. Drive TBP-2 terakhir diunggah 19 Desember 2026 sebelum build final terbaru; build final + laporan 20 Desember 2026 belum diunggah ulang ke Drive. Jangan klaim sudah diunggah sebelum tautannya ada.
- Dengar ulang bagian ASR yang belum pasti: `s2_01` "penyimpanan edge"; `s3_01` ekor "QEMU atau KVM"; `s3_02` "ACL"; `s3_04` "NGINX" dan "basic auth"; `s3_05` "no-new-privileges"; `s4_02` "tanpa LT"; `s8_04` "88%"; `s8_09` "aplikasi". Detail ada di field `catatan` JSON dan `dokumen/dubbing-tbp2.md`.
- Rekaman asli masih belum lengkap: 45 bagian memakai rekaman asli (20 Dendy + 25 Azkal), 33 bagian memakai klon sintetis (9 Dendy Cartesia, 4 Azkal Pocket TTS, 20 Sangga Pocket TTS); tidak ada edge-tts. Kalau ingin versi semua suara asli, rekam ulang bagian klon dan isi field `"audio"` per bagian; naskah tidak perlu diubah.
- Jangan mengklaim semua temuan I-7 tuntas, dashboard sudah HTTPS, backup terjadwal, atau `broker.key` sudah 0600. Yang benar: 5 tuntas, 2 sebagian, 1 belum (F-08), F-06 tidak dapat diuji di VM SeaBIOS; dashboard masih HTTP; `broker.key` masih 0644.

## Daftar periksa sebelum unggah

- [x] Durasi video dasar 10:35,6 (dalam rentang 10–12 menit).
- [x] Durasi video final 10:58,3 (intro 22,7 detik + video dasar 635,6 detik).
- [x] Hostname `uas-gateway` dan tanggal terlihat di layar (Demo A/B/C; `date` = 19 Des 2026, tanggal rekam ulang; data uji 18 Des 2026).
- [x] Kata sandi tidak tampil di layar (hanya `$DASH_PASS`).
- [x] Semua anggota menyebut nama serta peran (intro + penutup).
- [x] Audio final bersuara selesai diekspor (10:58,3; 42.811.762 B / 40,8 MiB).
- [ ] Semua bagian memakai rekaman asli anggota (45 rekaman asli; 33 klon sintetis: 9 Dendy, 4 Azkal, 20 Sangga).
- [x] Angka yang disebut sama dengan laporan dan `bukti-tbp2/` (khusus bpftrace, ikuti angka yang tampil di klip atau sebut sebagai bervariasi).
- [x] Video final diunggah ke YouTube 19 Desember 2026 dan tautannya ditempel di sampul: https://youtu.be/1dimblinOpc.
- [ ] Artifact build baru sudah diunggah ke Drive (unggahan sebelumnya 19 Desember 2026; verifikasi).
- [ ] Berkas baru diunggah ke LMS.
