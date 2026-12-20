#!/usr/bin/env python3
"""Merakit dokumen TBP-1 (Rancangan & Integrasi Awal) dari template UAS.

Semua angka diambil dari berkas bukti/*.txt hasil eksekusi nyata di VM
uas-gateway (18 Desember 2026, 05:30-05:35 WIB). Gambar berada di
 dokumen/gambar/ (dibuat oleh dokumen/buat_gambar.py).

Pemakaian:
    python3 dokumen/report_tbp1.py
    soffice --headless --convert-to pdf --outdir dokumen \
        dokumen/TBP-1_Rancangan_Integrasi_Awal_Kelompok1.docx
"""
import json
import os
import re
import sys

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "..", "tools"))
import docx_kit as dk  # noqa: E402

BUKTI = os.path.join(ROOT, "bukti")
GAMBAR = os.path.join(ROOT, "dokumen", "gambar")
TEMPLATE = os.environ.get(
    "TEMPLATE_UAS",
    "/home/dendy/Documents/Tugas/_lms/SO IF-IIIC/UAS/Template Laporan Proyek UAS.docx",
)
OUT = os.path.join(ROOT, "dokumen", "TBP-1_Rancangan_Integrasi_Awal_Kelompok1.docx")

JUDUL = "Rancang Bangun Gateway IoT Smart Farming Berbasis Linux/RTOS"
NAMA = [
    ("R1 Arsitek & Integrator", "Dendy Zainal Mutaqien", "250660121068"),
    ("R2 Penyimpanan & Pemulihan", "R. Sangga Buana", "250660121021"),
    ("R3 Keamanan", "M. Azkal Azkiya", "250660121107"),
    ("R4 Kinerja & Memori (digabung ke R2)", "R. Sangga Buana", "250660121021"),
]
HOST_VM = "uas-gateway"


# ---------------------------------------------------------------- bukti

def baca(nama):
    with open(os.path.join(BUKTI, nama), encoding="utf-8") as f:
        return f.read()


def sesudah(teks, penanda):
    baris = teks.splitlines()
    for i, b in enumerate(baris):
        if b.strip() == penanda:
            for c in baris[i + 1:]:
                if c.strip():
                    return c.strip()
    raise ValueError("penanda tidak ditemukan: " + penanda)


def koma(teks):
    """22.3 -> 22,3 (gaya angka Indonesia)."""
    return str(teks).replace(".", ",")


def ribuan(angka):
    """462848 -> 462.848 (gaya angka Indonesia)."""
    return f"{angka:,}".replace(",", ".")


def ambil_data():
    d = {}
    h = baca("01-host.txt")
    d["host"] = sesudah(h, "$ hostname")
    d["tanggal"] = sesudah(h, "$ date -Is")
    d["kernel"] = sesudah(h, "$ uname -r")
    d["nproc"] = sesudah(h, "$ nproc")
    d["docker"] = sesudah(h, "$ docker --version").replace("Docker version ", "").split(",")[0]
    d["compose"] = sesudah(h, "$ docker compose version").replace("Docker Compose ", "")
    for b in h.splitlines():
        if b.startswith("Mem:"):
            d["mem_total"] = b.split()[1]
            d["mem_pakai"] = b.split()[2]
        if b.startswith("Swap:"):
            d["swap"] = b.split()[1]

    r = baca("00-ringkasan.txt")
    d["ringkas"] = {}
    for b in r.splitlines():
        if ":" in b:
            k, v = b.split(":", 1)
            d["ringkas"][k.strip()] = v.strip()

    ps = baca("02b-compose-ps-ringkas.txt")
    d["healthy"] = len(re.findall(r"\(healthy\)", ps))
    d["jumlah_container"] = len(re.findall(r"^tani-", ps, flags=re.M))

    st = baca("03-docker-stats.txt")
    d["stats"] = {}
    for b in st.splitlines():
        m = re.match(r"^(tani-[a-z]+)\s+([\d.]+)%\s+([\d.]+)MiB / (\d+)MiB\s+([\d.]+)%\s+(\d+)$", b.strip())
        if m:
            d["stats"][m.group(1).split("-")[1]] = dict(
                cpu=m.group(2), pakai=m.group(3), batas=int(m.group(4)),
                persen=m.group(5), pids=m.group(6))
    assert len(d["stats"]) == 5
    d["total_pakai"] = sum(float(v["pakai"]) for v in d["stats"].values())
    d["total_batas"] = sum(v["batas"] for v in d["stats"].values())
    d["mem_min"] = min(float(v["pakai"]) for v in d["stats"].values())
    d["mem_max"] = max(float(v["pakai"]) for v in d["stats"].values())

    cg = baca("09-cgroup.txt")
    d["cgroup"] = {}
    for b in cg.splitlines():
        m = re.match(r"^(tani-[a-z]+)\s+memory\.max=(\d+)\s+cpu\.max=(\d+) (\d+)", b.strip())
        if m:
            d["cgroup"][m.group(1).split("-")[1]] = dict(
                mem=int(m.group(2)), cpu_max=int(m.group(3)), periode=int(m.group(4)))
    assert len(d["cgroup"]) == 5
    for k, v in d["cgroup"].items():
        assert v["mem"] == d["stats"][k]["batas"] * 1024 * 1024, k
        assert v["periode"] == 100000, k
    assert d["cgroup"]["api"]["cpu_max"] == 50000
    assert all(d["cgroup"][k]["cpu_max"] == 25000 for k in d["cgroup"] if k != "api")

    p = baca("04-penyimpanan.txt")
    m = re.search(r"^/dev/vda1\s+ext4\s+(\S+)\s+(\S+)\s+(\S+)\s+(\d+)%\s+/\s*$", p, flags=re.M)
    d["df"] = dict(size=m.group(1), used=m.group(2), avail=m.group(3), pct=m.group(4))
    d["mountpoint"] = sesudah(p, "$ docker volume inspect gateway-tani_tani-data --format '{{.Mountpoint}}'")
    m = re.search(r"^/dev/vda1 ext4\s+(\S+)\s+(\S+)\s+(\S+)\s+/\s*$", p, flags=re.M)
    d["findmnt"] = dict(size=m.group(1), used=m.group(2), avail=m.group(3))
    d["volumes"] = re.findall(r"^local\s+(\S+)$", p, flags=re.M)
    m = re.search(r"^\S+\s+\d+\s+\S+\s+\S+\s+(\d+)\s+\w+\s+\d+\s+[\d:]+\s+tani\.db$", p, flags=re.M)
    d["db_size"] = int(m.group(1))

    a = baca("05-api.txt")
    d["api_host"] = re.search(r'"host": "([^"]+)"', a).group(1)
    d["api_waktu"] = re.search(r'"waktu": "([^"]+)"', a).group(1)
    d["http_status"] = re.search(r"^(HTTP/[\d.]+ \d+ \w+)", a, flags=re.M).group(1)
    d["server"] = re.search(r"^Server: (\S+)", a, flags=re.M).group(1)
    d["judul_dash"] = re.search(r"<title>([^<]+)</title>", a).group(1)

    m6 = baca("06-mqtt.txt")
    d["mqtt"] = [json.loads(b) for b in m6.splitlines() if b.startswith('{"node"')]
    assert len(d["mqtt"]) == 3
    d["sensor_terkirim"] = re.findall(r"terkirim=(\d+) gagal=(\d+)", m6)[-1]
    d["logger_terima"] = re.findall(r"terima=(\d+) simpan=(\d+) gagal=(\d+)", m6)[-1]
    m = re.search(r"^\S+\s+\|\s+(12 node sensor mulai.*)$", m6, flags=re.M)
    d["sensor_mulai"] = m.group(1).strip()

    f7 = baca("07-aliran-data.txt")
    d["sebelum"] = int(sesudah(f7, "$ jumlah baris tabel pembacaan sebelum"))
    d["sesudah"] = int(sesudah(f7, "$ jumlah baris tabel pembacaan sesudah"))
    d["selisih"] = d["sesudah"] - d["sebelum"]
    d["logger_akhir"] = re.findall(r"terima=(\d+) simpan=(\d+) gagal=(\d+)", f7)[-1]
    assert d["selisih"] == 180
    assert d["selisih"] == int(d["ringkas"]["selisih 30 detik"])
    assert d["sesudah"] == int(d["ringkas"]["baris pembacaan"])
    assert d["sensor_terkirim"][1] == "0" and d["logger_akhir"][2] == "0"
    return d


D = ambil_data()


# ---------------------------------------------------------------- bantuan rakit

def isi_sel(cell, teks, ukuran=10, tebal=False):
    p = cell.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    r = p.add_run(teks)
    r.font.size = Pt(ukuran)
    r.bold = tebal


def ganti_par(p, teks):
    runs = p.runs
    runs[0].text = teks
    for r in runs[1:]:
        r.text = ""


def gambar_jaga(d, path, lebar_cm, ket):
    """dk.gambar + jaga gambar dan captionnya tetap satu halaman."""
    dk.gambar(d, path, lebar_cm, ket)
    d.paragraphs[-2].paragraph_format.keep_with_next = True


def ket_tabel(d, teks):
    p = d.add_paragraph(style="Normal")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(teks)
    r.font.size = Pt(9)
    r.italic = True
    return p


def nomor_butir(d, no, teks):
    p = d.add_paragraph(style="Normal")
    p.paragraph_format.left_indent = Cm(0.75)
    p.paragraph_format.first_line_indent = Cm(-0.45)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.add_run(f"{no}. {teks}")
    return p


def pustaka(d, teks):
    p = d.add_paragraph(style="Normal")
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.8)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(teks)
    r.font.size = Pt(8)
    return p


def siapkan_sampul(d):
    """Pertahankan halaman sampul template (9 elemen pertama), isi kolomnya."""
    body = d.element.body
    for ch in list(body)[9:]:
        if ch.tag.endswith("}sectPr"):
            continue
        body.remove(ch)
    paras = d.paragraphs
    ganti_par(paras[1], JUDUL)
    meta = d.tables[0]
    isi = [
        "C — IoT & Smart Farming",
        "Kelompok 1",
        "TBP-1 — Rancangan & Integrasi Awal",
        "belum tersedia (diunggah pada TBP-2)",
        "belum tersedia (diunggah pada UAS)",
        "folder lokal proyek-uas/ (repositori daring belum dibuat)",
    ]
    for i, teks in enumerate(isi):
        isi_sel(meta.rows[i].cells[1], teks, ukuran=10)
    peran = d.tables[1]
    for i, (peran_teks, nama, nim) in enumerate(NAMA, start=1):
        isi_sel(peran.rows[i].cells[0], peran_teks, ukuran=8.5)
        isi_sel(peran.rows[i].cells[1], nama, ukuran=9)
        isi_sel(peran.rows[i].cells[2], nim, ukuran=9)
        isi_sel(peran.rows[i].cells[3], HOST_VM, ukuran=9)


def pasang_kaki_dan_kepala(d):
    dk.nomor_halaman(d)
    for s in d.sections:
        p = s.header.paragraphs[0]
        p.text = ""
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = p.add_run("TBP-1 Rancangan & Integrasi Awal · Gateway Tani · Kelompok 1")
        r.font.size = Pt(8)
        r.italic = True


# ---------------------------------------------------------------- isi

ABSTRAK = (
    "Pemantauan lahan pertanian membutuhkan gateway IoT yang menerima data banyak node sensor, "
    "menyimpannya, dan menyajikan dashboard pada perangkat dengan sumber daya terbatas. Proyek ini "
    "merancang gateway-tani di atas VM Linux Debian 12 (2 vCPU, 1 GiB RAM) sebagai lima container "
    "Docker Compose: broker MQTT, logger, API, dashboard, dan simulator 12 node sensor. Rancangan "
    "memakai batas sumber daya cgroup v2 (0,25–0,50 CPU dan 64–128 MiB per container), root filesystem "
    "read-only dengan tmpfs, serta volume named untuk basis data SQLite dan persistensi broker. "
    f"Integrasi awal diuji di VM {D['host']} pada 18 Desember 2026: kelima container berjalan dan tiga "
    f"berstatus healthy, aliran data tercatat {D['selisih']} baris per 30 detik (12 node × 2 detik) tanpa "
    f"kegagalan, pemakaian memori {koma(round(D['mem_min'], 2))}–{koma(D['mem_max'])} MiB per container "
    "(di bawah limit 64–128 MiB), dan tani.db tersimpan pada volume gateway-tani_tani-data di filesystem "
    "ext4 /dev/vda1. Rancangan ini menjadi dasar pengujian kinerja, pemulihan, dan hardening pada TBP-2."
)


def abstrak(d):
    dk.h1(d, "Abstrak")
    dk.par(d, ABSTRAK)
    p = d.add_paragraph(style="Normal")
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("Kata kunci: ")
    r.bold = True
    p.add_run("gateway IoT, smart farming, Docker Compose, cgroup v2, MQTT")


def bab1(d):
    dk.h1(d, "Bab 1 Pendahuluan")
    dk.h2(d, "1.1 Latar Belakang")
    dk.par(d, (
        "Kelas C mata kuliah Sistem Operasi mengangkat tema IoT dan smart farming. Node sensor di lahan "
        "membaca suhu, kelembapan udara, kelembapan tanah, dan cahaya, lalu mengirimkannya ke gateway. "
        "Gateway menerima data banyak node, menyimpannya, menyajikan API dan dashboard, serta kelak "
        "mengendalikan pompa dan katup irigasi. Karena berjalan terus-menerus, layanannya perlu dipisah, "
        "dibatasi sumber dayanya, dan disimpan di media yang tidak hilang saat container dibuat ulang."))
    dk.par(d, (
        "Proyek menindaklanjuti kepingan #8–#13 (I-5, I-6, K-4, K-5, I-7, K-6) dan mengembangkan starter "
        "kit gateway-tani dari dosen—API Python dengan SQLite, dashboard web, dan simulator sensor—menjadi "
        "lima layanan container di dalam VM Linux dengan batas CPU/RAM, volume persisten, dan lapisan node "
        "sensor MQTT. Untuk kelompok tiga orang, R4 digabung ke R2. Dokumen ini adalah luaran TBP-1: "
        "piagam proyek (Bab 1), landasan teori (Bab 2), dan rancangan beserta bukti integrasi awal (Bab 3)."))

    dk.h2(d, "1.2 Rumusan Masalah")
    nomor_butir(d, 1, (
        "Bagaimana merancang arsitektur gateway IoT smart farming yang menjalankan broker MQTT, logger, "
        "API, dashboard, dan node sensor sebagai container terpisah di dalam VM Linux, lengkap dengan "
        "alokasi CPU/RAM dan volume?"))
    nomor_butir(d, 2, (
        "Bagaimana rancangan penyimpanan dan batas sumber daya menjaga keutuhan data sensor serta menahan "
        "pemakaian memori dan CPU di bawah batas?"))
    nomor_butir(d, 3, (
        "Bagaimana perangkat node sensor terhubung ke layanan proyek melalui MQTT, dan sejauh mana "
        "integrasi awal terbukti di VM?"))

    dk.h2(d, "1.3 Tujuan dan Metrik Keberhasilan")
    dk.par(d, (
        "Tujuan proyek adalah membangun gateway IoT yang terisolasi dalam container, hemat sumber daya, "
        "dan persisten datanya, serta menghubungkan node sensor ke layanan gateway. Tabel 1 merumuskan "
        "lima metrik keberhasilan beserta cara pengukuran dan targetnya."))
    ket_tabel(d, "Tabel 1. Metrik keberhasilan TBP-1, cara mengukur, dan target.")
    dk.tabel(d,
        ["Metrik", "Cara mengukur", "Target"],
        [
            ["Layanan aktif", "docker compose ps: jumlah container Up dan (healthy)",
             "5/5 Up; 3 layanan ber-healthcheck berstatus healthy"],
            ["Aliran data end-to-end", "Selisih COUNT(*) tabel pembacaan sebelum–sesudah 30 detik; log logger gagal=",
             "180 baris/30 detik (12 node × 2 detik); gagal = 0"],
            ["Kepatuhan batas memori", "docker stats --no-stream; memory.max cgroup v2",
             "RSS tiap container ≤ 70% limit (64–128 MiB); tanpa OOM"],
            ["Kepatuhan batas CPU", "cpu.max cgroup v2 tiap container",
             "api 0,50 CPU; empat lainnya 0,25 CPU dari 2 vCPU"],
            ["Persistensi data", "docker volume inspect, findmnt -T, ls -l volume tani-data",
             "tani.db ada di volume gateway-tani_tani-data pada ext4 /dev/vda1"],
        ],
        lebar=[3.6, 6.8, 5.8], ukuran=8.5)

    dk.h2(d, "1.4 Ruang Lingkup")
    dk.par(d, (
        "Ruang lingkup TBP-1 mencakup piagam proyek; rancangan arsitektur host → VM → container → "
        "volume → klien beserta alokasi CPU/RAM; integrasi awal kelima layanan dengan Docker Compose di "
        "VM Debian 12 memakai batas sumber daya dan volume (bukti: docker compose ps, docker stats, df "
        "-hT, hostname, date); elaborasi K-6 pada Subbab 3.4; dan rencana pengujian pada Subbab 3.5."))
    dk.par(d, (
        "Di luar ruang lingkup TBP-1: autentikasi dan TLS MQTT, uji beban baseline versus optimasi, uji "
        "pemulihan, hardening terverifikasi, kajian tren SO, artikel, video, dan lembar kontribusi akhir. "
        "Semua itu dijadwalkan pada TBP-2 dan UAS."))
    ket_tabel(d, "Tabel 2. Pembagian peran R1–R4 dan hostname VM kerja (kelompok tiga orang: R4 digabung ke R2).")
    dk.tabel(d,
        ["Peran", "Nama", "NIM", "Hostname VM"],
        [[p, n, nim, HOST_VM] for p, n, nim in NAMA],
        lebar=[5.6, 4.4, 3.0, 3.2], ukuran=8.5)
    dk.par(d, (
        "R1 menyatukan arsitektur dan kode integrasi, R2 memegang penyimpanan, pemulihan, dan kinerja "
        f"(R4), serta R3 keamanan; seluruh peran memakai VM yang sama ({HOST_VM})."))


def bab2(d):
    dk.h1(d, "Bab 2 Landasan Teori")
    dk.par(d, "Rancangan ini memakai enam kepingan materi kelas dalam lima pokok bahasan.")
    dk.bullet(d, (
        "Memori virtual memisahkan alamat logis proses dari memori fisik melalui paging dan demand "
        "paging; halaman dapat diganti ke swap (Silberschatz et al., 2018; Tanenbaum & Bos, 2023). "
        "Container memakai satu kernel, sehingga batas memori ditegakkan cgroup v2 melalui memory.max "
        "(Linux Kernel Documentation, n.d.-a). Dengan 972 MiB RAM dan swap 0 B, seluruh layanan harus "
        "muat dalam 384 MiB limit container."),
        tebal_awal="Memori virtual, paging, dan page replacement (I-5, I-6). ")
    dk.bullet(d, (
        "ext4 memakai journal untuk konsistensi metadata setelah crash dan extent untuk alokasi blok "
        "(Linux Kernel Documentation, n.d.-b). Volume named Docker disimpan di /var/lib/docker/volumes "
        "dan dipasang ke container sehingga data terpisah dari image read-only (Docker Inc., n.d.). Pada "
        "node sensor, K-4 memakai partisi data F2FS di kartu SD (K-4 Kelompok 1, 2026); di VM gateway, "
        "pemisahan itu menjadi volume tani-data dan broker-data."), tebal_awal="Sistem berkas (K-4). ")
    dk.bullet(d, (
        "QEMU/KVM menjalankan VM uas-gateway dengan akselerasi /dev/kvm; container di dalamnya berbagi "
        "kernel VM tetapi terisolasi namespace dan cgroup (Tanenbaum & Bos, 2023). K-5 menunjukkan beban "
        "container lebih ringan daripada VM karena tanpa kernel tamu kedua (K-5 Kelompok 1, 2026). Lima "
        "layanan dijadikan container dalam satu VM agar isolasi VM tetap ada."), tebal_awal="Virtualisasi dan container (K-5). ")
    dk.bullet(d, (
        "Hak istimewa minimum diterapkan lewat user non-root (UID 10001–10003), root filesystem "
        "read-only, dan tmpfs hanya untuk path yang ditulis (Silberschatz et al., 2018). Port broker 1883 "
        "dan API 5000 tidak dipublikasikan; hanya dashboard :8080 yang terbuka. Broker masih "
        "allow_anonymous dan tanpa ACL topik, yang oleh audit I-7 dinilai sebagai risiko (I-7, 2026), "
        "sehingga TBP-2 menambahkan password_file, ACL, dan TLS."), tebal_awal="Keamanan sistem operasi (I-7). ")
    dk.bullet(d, (
        "K-6 membandingkan FreeRTOS, Zephyr, dan Linux tertanam (FreeRTOS, n.d.; Zephyr Project, n.d.; "
        "K-6 Kelompok 1, 2026). Node sensor berkomunikasi lewat MQTT, model publish/subscribe bertopik "
        "hierarkis dengan QoS 0–2 (OASIS, 2019); topik tani/sensor/<id> dan QoS 1 dipakai agar banyak "
        "node dapat mengirim ke satu broker tanpa saling mengetahui alamat (Eclipse Mosquitto, n.d.)."),
        tebal_awal="Sistem operasi perangkat (K-6). ")


def bab3(d):
    S = D["stats"]
    C = D["cgroup"]
    dk.h1(d, "Bab 3 Rancangan Sistem")

    # 3.1
    dk.h2(d, "3.1 Arsitektur")
    dk.par(d, (
        "Rancangan mengikuti rantai host → VM → container → volume → perangkat klien (Gambar 1). Host "
        "fisik (elementary OS 8, 16 vCPU, 14 GiB RAM) menjalankan QEMU/KVM dengan akselerasi /dev/kvm "
        "untuk VM uas-gateway ber-image cloud Debian 12 bookworm: 2 vCPU, 1 GiB RAM "
        f"({D['mem_total']} terbaca di guest), swap {D['swap']}, disk qcow2 10 GiB, Docker CE + Compose "
        f"dari cloud-init, dan kernel {D['kernel']}."))
    dk.par(d, (
        "Di dalam VM, lima container berbagi jaringan bridge Compose. tani-sensor (12 node N01–N12, satu "
        "thread per node) mem-publish JSON ke tani/sensor/<node> dengan QoS 1; tani-broker (Eclipse "
        "Mosquitto 2) meneruskannya; tani-logger berlangganan tani/sensor/+ dan mengirim HTTP POST "
        "/api/sensor ke tani-api (Python 3.12) yang menulis ke SQLite /data/tani.db; tani-dashboard "
        "(nginx 1.27) menyajikan halaman di port 8080 dan mem-proxy /api/. Hanya port 8080 yang "
        "dipublikasikan ke host (hostfwd 28081 → VM 8080)."))
    gambar_jaga(d, os.path.join(GAMBAR, "arsitektur.png"), 11.8,
              "Gambar 1. Arsitektur host → VM uas-gateway → lima container → volume → perangkat klien dan aliran data.")

    # 3.2
    dk.h2(d, "3.2 Alokasi Sumber Daya")
    dk.par(d, (
        "Batas CPU dan memori ditetapkan di deploy.resources.limits; Compose menerapkannya sebagai "
        "batas container yang ditegakkan kernel lewat cgroup v2 (Docker Inc., n.d.). Root filesystem "
        "container read-only; hanya path yang ditulis yang memakai tmpfs atau volume. Tabel 3 "
        "merangkum alokasi; TZ Asia/Jakarta diset pada api, logger, dan sensor agar waktunya WIB."))
    ket_tabel(d, "Tabel 3. Alokasi CPU, memori, dan volume tiap container (docker-compose.yml).")
    dk.tabel(d,
        ["Container/layanan", "Image", "Batas CPU", "Batas memori", "Volume"],
        [
            ["tani-broker", "eclipse-mosquitto:2", "0,25", "64 MiB",
             "broker-data:/mosquitto/data; broker-log:/mosquitto/log; conf (ro)"],
            ["tani-api", "gateway-tani-api:1 (python:3.12-slim)", "0,50", "128 MiB",
             "tani-data:/data; tmpfs /tmp 8 MB"],
            ["tani-dashboard", "gateway-tani-dashboard:1 (nginx:1.27-alpine)", "0,25", "64 MiB",
             "tmpfs /var/cache/nginx 16 MB, /var/run 1 MB, /var/log/nginx 4 MB"],
            ["tani-logger", "gateway-tani-logger:1 (python:3.12-slim)", "0,25", "64 MiB", "tmpfs /tmp 8 MB"],
            ["tani-sensor", "gateway-tani-sensor:1 (python:3.12-slim)", "0,25", "64 MiB", "tmpfs /tmp 8 MB"],
        ],
        lebar=[2.4, 5.0, 1.6, 2.0, 5.2], ukuran=8.5)
    dk.par(d, (
        "Total batas CPU 1,50 inti dari 2 vCPU dan total batas memori 384 MiB (4 × 64 + 128) dari "
        f"{D['mem_total']} RAM guest; sisanya sekitar 588 MiB untuk kernel, Docker, dan page cache. Tanpa "
        "swap, halaman tidak dapat dipindahkan ke disk; container yang menyentuh memory.max "
        "menjadi korban OOM di cgroup-nya sendiri tanpa mengganggu layanan lain (Linux Kernel "
        "Documentation, n.d.-a; Silberschatz et al., 2018). api memperoleh porsi terbesar (0,50 CPU, 128 "
        "MiB) karena memuat SQLite dan ThreadingHTTPServer."))

    # 3.3
    dk.h2(d, "3.3 Rancangan Penyimpanan (Kepingan #10)")
    dk.par(d, (
        f"VM memakai satu partisi root ext4 /dev/vda1 berukuran {koma(D['df']['size'])} dengan "
        f"{koma(D['df']['used'])} terpakai ({D['df']['pct']}%) dan {koma(D['df']['avail'])} tersedia (df -hT, "
        "Gambar 3). ext4 dipilih karena journaling, extent, dan perkakas standar (Linux Kernel "
        "Documentation, n.d.-b); disk VM tidak aus seperti kartu SD pada K-4 yang memakai F2FS dan root "
        "read-only (K-4 Kelompok 1, 2026)."))
    dk.par(d, (
        "Tiga volume named terdaftar: gateway-tani_tani-data, gateway-tani_broker-data, dan "
        f"gateway-tani_broker-log. Volume tani-data dipasang ke /data pada tani-api dengan mountpoint "
        f"{D['mountpoint']} di /dev/vda1 ext4 (findmnt -T). Berkas tani.db berukuran {ribuan(D['db_size'])} byte "
        "pada 05:30 WIB milik UID 10001 (user tani di container; di host tampil sebagai systemd-journal). "
        "Karena data ada di volume, bukan lapisan image, pembuatan ulang container "
        f"tidak menghapusnya: jumlah baris terus bertambah {ribuan(D['sebelum'])} → {ribuan(D['sesudah'])}."))
    dk.par(d, (
        "Skema SQLite berisi empat tabel: node (12 node, zona A–D), pembacaan (suhu, kelembapan_udara, "
        "kelembapan_tanah, cahaya) dengan indeks idx_pembacaan_node(id_node, id), aktuator (8 pompa dan "
        "katup), dan log_kendali. Saat volume kosong, entrypoint tani-api menjalankan generate_data.py: "
        "12 node × 288 pembacaan (riwayat 24 jam, interval 5 menit) = 3.456 baris. Aliran MQTT kemudian "
        "menambah 6 baris/detik (±518.400 baris/hari); dengan rata-rata ±80 byte/baris "
        f"({ribuan(D['db_size'])} / {ribuan(D['sesudah'])}), pertumbuhannya ±41 MB/hari sehingga sisa 7,5 GiB "
        "cukup ±6 bulan."))
    dk.par(d, (
        "Rencana backup (diuji pada TBP-2): salinan konsisten dengan sqlite3 tani.db “.backup …” atau "
        "VACUUM INTO, dikompres dan diberi checksum harian, serta snapshot qcow2 (qemu-img snapshot). "
        "Target RPO ≤ 24 jam (≤ 1 jam bila backup per jam) dan RTO ≤ 15 menit."))

    # 3.4
    dk.h2(d, "3.4 Lapisan Perangkat — Elaborasi K-6 (Kepingan #13)")
    dk.par(d, (
        "Lapisan klien mengikuti rekomendasi K-6: node sensor berbasis RTOS atau Linux tertanam yang "
        "mengirim bacaan ke gateway (K-6 Kelompok 1, 2026). Karena tidak ada papan mikrokontroler fisik, "
        "node disimulasikan container tani-sensor: 12 thread, masing-masing node N01–N12 dengan koneksi "
        "MQTT sendiri (app/sensor_mqtt.py). Tabel 4 membandingkan tiga sistem operasi perangkat."))
    ket_tabel(d, "Tabel 4. Perbandingan FreeRTOS, Zephyr, dan Linux tertanam untuk lapisan perangkat proyek.")
    dk.tabel(d,
        ["Aspek", "FreeRTOS", "Zephyr", "Linux tertanam"],
        [
            ["Bentuk dan penjadwalan", "Kernel RTOS kecil; task preemptive berprioritas, queue, semaphore",
             "RTOS modular; thread berprioritas, IPC, device tree, Kconfig",
             "Kernel Linux + user space; proses terisolasi; PREEMPT_RT opsional"],
            ["Pengelolaan memori", "RAM statis/terbatas, allocator dipilih saat konfigurasi; MCU kecil",
             "Pool/heap kernel; subsistem dipilih saat build",
             "Virtual memory, page cache; SoC ber-MMU, RAM puluhan MB"],
            ["Keamanan dan pembaruan", "Permukaan kecil; isolasi MPU di port tertentu; OTA sendiri",
             "Isolasi memori, secure boot, crypto; OTA via stack produk",
             "Izin matang, tooling patch luas; komponen banyak dirawat"],
            ["Kebutuhan perangkat", "MCU RAM puluhan KB, flash kecil",
             "MCU RAM/flash lebih besar; dukungan papan bervariasi",
             "SoC ber-MMU, RAM puluhan MB, media penyimpanan"],
            ["Peran di proyek", "Node baterai sangat hemat atau terikat SDK vendor",
             "Rekomendasi utama node sensor baru (K-6)",
             "Gateway tepi: broker, dashboard, penyimpanan (VM Debian 12)"],
        ],
        lebar=[2.6, 4.5, 4.5, 4.5], ukuran=7.8)
    dk.par(d, (
        "Rekomendasi K-6 dipertahankan: Zephyr untuk node sensor baru karena subsistem dan konfigurasinya "
        "memudahkan pemeliharaan lintas papan; FreeRTOS untuk node sangat terbatas atau terikat SDK "
        "vendor; Linux tertanam untuk gateway yang menjalankan broker, dashboard, dan penyimpanan (K-6 "
        "Kelompok 1, 2026)."))
    dk.par(d, (
        f"Demonstrasi 18 Desember 2026 pukul 05:30 WIB (Gambar 4): pertama, mosquitto_sub -t 'tani/sensor/#' "
        f"-C 3 -W 15 menerima tiga pesan JSON dari {D['mqtt'][0]['node']}, {D['mqtt'][1]['node']}, dan "
        f"{D['mqtt'][2]['node']} dengan waktu_node {D['mqtt'][0]['waktu_node']}; kedua, log tani-sensor mencatat “{D['sensor_mulai']}” "
        f"dan “terkirim={D['sensor_terkirim'][0]} gagal={D['sensor_terkirim'][1]}”, lalu log tani-logger sesaat kemudian “terima={D['logger_terima'][0]} "
        f"simpan={D['logger_terima'][1]} gagal={D['logger_terima'][2]}”; ketiga, curl ke http://localhost:8080/api/status dibalas "
        f"{D['http_status']} berisi host {D['api_host']} dan waktu {D['api_waktu']}, dan halaman dashboard berjudul "
        f"“{D['judul_dash']}”."))
    dk.bullet(d, (
        "Node mengirim MQTT ke broker:1883 (nama layanan Compose) pada topik tani/sensor/<id>, QoS 1 "
        "(at-least-once), keepalive 30 detik, payload JSON (node, zona, suhu, kelembapan_udara, "
        "kelembapan_tanah, cahaya, waktu_node). tani-logger berlangganan tani/sensor/+ lalu HTTP POST "
        "/api/sensor; tani-api menyimpan ke SQLite dan melayani /api/status, /api/node, /api/data, "
        "/api/aktuator."), tebal_awal="Protokol. ")
    dk.bullet(d, (
        "Broker masih allow_anonymous true sehingga belum aman (I-7, 2026). Port 1883 dan 5000 tidak "
        "dipublikasikan ke host; hanya dashboard 8080. Container buatan proyek berjalan sebagai user non-root "
        "(UID 10001 api, 10002 logger, 10003 sensor) dengan root filesystem read-only. Rencana TBP-2: "
        "allow_anonymous false, password_file, ACL (node hanya publish ke topiknya, logger hanya "
        "subscribe tani/sensor/+), dan TLS port 8883."), tebal_awal="Izin. ")
    dk.bullet(d, (
        "Firmware node (Zephyr/FreeRTOS) direncanakan memakai OTA image ganda bertanda tangan dengan "
        "rollback (misalnya MCUboot). Pada simulator, image dibangun ulang dari Dockerfile (tag versi "
        "gateway-tani-sensor:1) lalu docker compose up -d sensor; data di volume tidak tersentuh."), tebal_awal="Pembaruan. ")
    dk.bullet(d, (
        "Node MCU tanpa MMU ber-RAM puluhan–ratusan KiB dan flash terbatas; satu pesan JSON ±150 byte "
        f"tiap 2 detik per node (12 node = 6 pesan/detik). Di gateway, tani-sensor dibatasi 0,25 CPU dan 64 "
        f"MiB (terukur {koma(S['sensor']['pakai'])} MiB, {S['sensor']['pids']} PIDs untuk 12 thread dan loop MQTT), "
        f"tani-broker 0,25 CPU dan 64 MiB (terukur {koma(S['broker']['pakai'])} MiB). Rencana uji 100 node (Tabel 5) "
        "menguji ulang batas ini."), tebal_awal="Batasan sumber daya. ")

    # 3.5
    dk.h2(d, "3.5 Rencana Pengujian")
    dk.par(d, (
        "Pengujian TBP-2 membandingkan baseline (batas longgar, tanpa optimasi) dengan kondisi setelah "
        "optimasi (batas Tabel 3, indeks dan mode jurnal SQLite, container read-only). Skenario fungsional "
        "diulang tiga kali, uji keamanan sekali; metrik diambil dari docker stats, cgroup v2 (memory.current, memory.events, "
        "cpu.stat), log container, dan kueri SQLite, lalu dirata-rata ke tabel baseline vs optimasi pada "
        "Bab 4 (Tabel 5)."))
    ket_tabel(d, "Tabel 5. Rencana pengujian TBP-2: skenario, alat/perintah, metrik, target, dan pengulangan.")
    dk.tabel(d,
        ["Skenario", "Alat/perintah", "Metrik", "Target", "Ulang"],
        [
            ["Throughput aliran data (12 → 100 node)", "docker stats; COUNT(*) pembacaan; logs logger",
             "baris/30 detik; CPU %; RSS; gagal", "≥ 180 baris/30 detik (12 node); 0 gagal", "3×"],
            ["Batas memori api (beban alokasi)", "memory.max/current/events; docker inspect",
             "RSS puncak; oom_kill; container hidup", "RSS < 70% limit; oom_kill = 0", "3×"],
            ["Batas CPU (beban penuh)", "cpu.max; cpu.stat nr_throttled; docker stats",
             "CPU %; periode throttle", "CPU ≤ batas; tanpa timeout", "3×"],
            ["Persistensi volume (recreate)", "compose up -d --force-recreate; COUNT(*); volume inspect",
             "selisih baris; berkas tani.db", "selisih 0 baris; tani.db utuh", "3×"],
            ["Pemulihan basis data (restore)", "sqlite3 .backup; tar volume; qemu-img snapshot",
             "RTO; RPO; berhasil?", "RTO ≤ 15 menit; RPO ≤ 1 jam", "3×"],
            ["Broker putus saat node mengirim", "compose stop broker; mosquitto_sub; logs",
             "pesan hilang; waktu reconnect", "reconnect ≤ 10 detik; 0 baris hilang", "3×"],
            ["Keamanan sebelum–sesudah hardening", "ss -tulpn; docker inspect; mosquitto_pub anonim",
             "port terbuka; akses anonim; user", "hanya 8080+SSH; anonim ditolak; non-root", "1×"],
            ["Kinerja API dan dashboard", "curl -w; ab/hey; docker stats",
             "latensi p95; error rate; RSS", "p95 ≤ 200 ms; error 0%", "3×"],
        ],
        lebar=[3.2, 4.8, 3.3, 3.7, 1.2], ukuran=7.8)

    # 3.6
    dk.h2(d, "3.6 Bukti Integrasi Awal")
    dk.par(d, (
        f"Seluruh bukti diambil di dalam VM {D['host']} (Debian 12, kernel {D['kernel']}, {D['nproc']} vCPU, "
        f"{D['mem_total']} RAM, swap {D['swap']}) pada 18 Desember 2026 pukul 05:30:36–05:31:11 WIB dengan "
        f"Docker {D['docker']} dan Compose {D['compose']}. Sepuluh transkrip ada di bukti/ "
        "(00-ringkasan.txt–09-cgroup.txt) ditambah 02b-compose-ps-ringkas.txt (±05:35 WIB). Gambar 2–4 "
        "adalah render terminal dari transkrip itu karena VM tanpa desktop."))
    dk.par(d, (
        f"Ringkasan hasil: (1) kelima container Up dan {D['healthy']} healthy (tani-api, tani-broker, "
        f"tani-dashboard); (2) docker stats: tani-sensor {koma(S['sensor']['pakai'])}/64 MiB ({koma(S['sensor']['persen'])}%), "
        f"tani-logger {koma(S['logger']['pakai'])}/64 ({koma(S['logger']['persen'])}%), tani-api {koma(S['api']['pakai'])}/128 "
        f"({koma(S['api']['persen'])}%), tani-dashboard {koma(S['dashboard']['pakai'])}/64 ({koma(S['dashboard']['persen'])}%), "
        f"tani-broker {koma(S['broker']['pakai'])}/64 ({koma(S['broker']['persen'])}%), total {koma(round(D['total_pakai'], 2))} MiB "
        f"dari {D['total_batas']} MiB; (3) cgroup v2 cocok dengan Tabel 3: memory.max tani-api "
        f"{ribuan(C['api']['mem'])} dan lainnya {ribuan(C['broker']['mem'])}, cpu.max tani-api “{C['api']['cpu_max']} {C['api']['periode']}” "
        f"dan lainnya “{C['broker']['cpu_max']} {C['broker']['periode']}”; (4) /dev/vda1 ext4 {koma(D['df']['size'])}, {koma(D['df']['used'])} "
        f"terpakai ({D['df']['pct']}%), findmnt -T volume tani-data menunjuk /dev/vda1 ext4, tani.db {ribuan(D['db_size'])} "
        f"byte; (5) HTTP :8080 membalas {D['http_status']}: /api/status berisi host {D['api_host']} dan waktu "
        f"{D['api_waktu']}, /api/node berisi data node, dashboard {D['server']} berjudul “{D['judul_dash']}”; "
        f"(6) aliran data {ribuan(D['sebelum'])} → {ribuan(D['sesudah'])} baris dalam 30 detik = {D['selisih']} baris (12 node × 2 "
        f"detik), log sensor “terkirim={D['sensor_terkirim'][0]} gagal={D['sensor_terkirim'][1]}”, log logger "
        f"“terima={D['logger_akhir'][0]} simpan={D['logger_akhir'][1]} gagal={D['logger_akhir'][2]}” (kumulatif tiap container)."))
    gambar_jaga(d, os.path.join(GAMBAR, "bukti-1-container.png"), 12.2,
              "Gambar 2. hostname, date -Is, docker compose ps, dan docker stats di VM uas-gateway (bukti/01, 02b, 03).")
    gambar_jaga(d, os.path.join(GAMBAR, "bukti-2-penyimpanan.png"), 10.5,
              "Gambar 3. df -hT, daftar volume, mountpoint tani-data, dan tani.db (bukti/04; overlay diringkas).")
    gambar_jaga(d, os.path.join(GAMBAR, "bukti-3-alur.png"), 12.2,
              "Gambar 4. Alur data: HTTP :8080, tiga pesan MQTT tani/sensor/#, log logger, serta +180 baris/30 detik (bukti/05–07).")


def daftar_pustaka(d):
    dk.h1(d, "Daftar Pustaka")
    for teks in [
        "Docker Inc. (n.d.). Docker Docs — Compose file reference: deploy.resources dan volumes. https://docs.docker.com/reference/compose-file/deploy/",
        "Eclipse Mosquitto. (n.d.). mosquitto.conf(5) manual page. https://mosquitto.org/man/mosquitto-conf-5.html",
        "FreeRTOS. (n.d.). FreeRTOS Kernel Book and Documentation. https://www.freertos.org/Documentation/02-Kernel/00-Index",
        "I-5. (2026). Translasi Alamat dan Manajemen Memori (Laporan TI-5, Kepingan #8). Program Studi Informatika, Universitas Sebelas April.",
        "I-6. (2026). Simulasi Page Replacement dan Analisis Virtual Memory (Laporan TI-6, Kepingan #9). Program Studi Informatika, Universitas Sebelas April.",
        "I-7. (2026). Audit Keamanan Gateway IoT: Daftar Periksa, Temuan Risiko, dan Rekomendasi Mitigasi pada VM Gateway Kebun (Laporan TI-7, Kepingan #12). Program Studi Informatika, Universitas Sebelas April.",
        "K-4 Kelompok 1. (2026). Perancangan Sistem Berkas dan Penyimpanan untuk Pencatatan Log Sensor pada Kartu SD (Laporan TK-4C, Kepingan #10). Program Studi Informatika, Universitas Sebelas April.",
        "K-5 Kelompok 1. (2026). Implementasi dan Perbandingan VM dan Container (Laporan TK-5C, Kepingan #11). Program Studi Informatika, Universitas Sebelas April.",
        "K-6 Kelompok 1. (2026). Kajian SO Mobile dan Embedded (Laporan TK-6C, Kepingan #13). Program Studi Informatika, Universitas Sebelas April.",
        "Linux Kernel Documentation. (n.d.-a). Control Group v2. https://docs.kernel.org/admin-guide/cgroup-v2.html",
        "Linux Kernel Documentation. (n.d.-b). ext4 General Information. https://docs.kernel.org/filesystems/ext4/general.html",
        "OASIS. (2019). MQTT Version 5.0 (OASIS Standard). https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html",
        "Silberschatz, A., Galvin, P. B., & Gagne, G. (2018). Operating System Concepts (10th ed.). Wiley.",
        "Tanenbaum, A. S., & Bos, H. (2023). Modern Operating Systems (5th ed.). Pearson.",
        "Zephyr Project. (n.d.). Kernel Services. https://docs.zephyrproject.org/latest/kernel/services/index.html",
    ]:
        pustaka(d, teks)


def rapikan_jarak(d):
    """Rapatkan jarak antarbagian (font dan ukuran heading tetap sesuai template)."""
    st = d.styles
    st["Heading 1"].paragraph_format.space_before = Pt(11)
    st["Heading 2"].paragraph_format.space_before = Pt(5.5)
    for p in d.paragraphs:
        sa = p.paragraph_format.space_after
        sb = p.paragraph_format.space_before
        if p._p.xpath(".//w:drawing"):
            p.paragraph_format.space_before = Pt(3)
        if p.style.name == "Normal" and sa is not None:
            if abs(sa.pt - 6) < 0.01:
                p.paragraph_format.space_after = Pt(3)
            elif abs(sa.pt - 3) < 0.01:
                p.paragraph_format.space_after = Pt(2)
            elif abs(sa.pt - 10) < 0.01:
                p.paragraph_format.space_after = Pt(4)


def main():
    d = docx.Document(TEMPLATE)
    siapkan_sampul(d)
    abstrak(d)
    bab1(d)
    bab2(d)
    bab3(d)
    daftar_pustaka(d)
    pasang_kaki_dan_kepala(d)
    rapikan_jarak(d)
    cp = d.core_properties
    cp.title = "TBP-1 Rancangan & Integrasi Awal — Gateway IoT Smart Farming Berbasis Linux/RTOS"
    cp.subject = "Sistem Operasi (USA-WP2260110) — Kelas C, IoT & Smart Farming"
    cp.author = "Kelompok 1 — Dendy Zainal Mutaqien, R. Sangga Buana, M. Azkal Azkiya"
    cp.last_modified_by = "Kelompok 1"
    cp.keywords = "gateway IoT; smart farming; Docker Compose; cgroup v2; MQTT"
    cp.comments = "Dokumen TBP-1 Kelompok 1, 18 Desember 2026"
    cp.category = "Laporan TBP-1"
    d.save(OUT)
    print("tersimpan:", OUT)


if __name__ == "__main__":
    main()
