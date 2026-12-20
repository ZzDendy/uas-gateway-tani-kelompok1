#!/usr/bin/env python3
"""Merakit monograf UAS final dari template UAS.

Adaptasi report_tbp2.py; laporan TBP-2 asli tidak ditimpa. Angka dibaca dari
bukti-tbp2/ (transkrip VM uas-gateway, 18 Desember 2026) dan
ringkasan-kinerja.json. Gambar berada di dokumen/gambar-tbp2/.

Pemakaian:
    /home/dendy/Documents/Tugas/SO/.venv/bin/python dokumen/buat_monograf_uas.py
    soffice --headless --convert-to pdf --outdir dokumen \
        dokumen/Monograf_UAS_Kelompok1.docx
"""
import json
import os
import re
import sys
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT.parent / "tools"))
import docx_kit as dk  # noqa: E402

BUKTI = ROOT / "bukti-tbp2"
GAMBAR = ROOT / "dokumen" / "gambar-tbp2"
TEMPLATE = os.environ.get(
    "TEMPLATE_UAS",
    "/home/dendy/Documents/Tugas/_lms/SO IF-IIIC/UAS/Template Laporan Proyek UAS.docx",
)
OUT = ROOT / "dokumen" / "Monograf_UAS_Kelompok1.docx"

JUDUL = "Rancang Bangun Gateway IoT Smart Farming Berbasis Linux/RTOS"
NAMA = [
    ("R1 Arsitek & Integrator", "Dendy Zainal Mutaqien", "250660121068"),
    ("R2 Penyimpanan & Pemulihan", "R. Sangga Buana", "250660121021"),
    ("R3 Keamanan", "M. Azkal Azkiya", "250660121107"),
]
HOST_VM = "uas-gateway"
TANGGAL_UAS = "20 Desember 2026"
VIDEO_TBP2 = "https://youtu.be/1dimblinOpc"


def video_final_uas():
    for pola in ("*UAS*Final*.mp4", "*Final*UAS*.mp4"):
        found = sorted((ROOT / "dokumen").glob(pola))
        if found:
            return found[0]
    return None


def berkas_kontribusi():
    folder = ROOT / "lembar-kontribusi"
    if not folder.is_dir():
        return None, []
    return folder, sorted(p.name for p in folder.glob("*") if p.is_file())


def catatan_kontribusi():
    folder, berkas = berkas_kontribusi()
    if folder:
        return (f"Lembar per anggota di {folder.relative_to(ROOT)}/ ({len(berkas)} berkas); "
                "usulan 60/20/20, belum ditandatangani")
    return ("Lembar per anggota disiapkan di lembar-kontribusi/ (belum ada saat build); "
            "usulan 60/20/20, belum ditandatangani")


def catatan_video_uas():
    berkas = video_final_uas()
    if berkas:
        return f"Berkas {berkas.name} tersedia; tautan YouTube setelah unggah"
    return "Dalam finalisasi; berkas final UAS dan tautan YouTube menyusul"


def baca(nama):
    return (BUKTI / nama).read_text(encoding="utf-8")


def koma(x, n=2):
    s = f"{x:,.{n}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def ribuan(x):
    return f"{int(x):,}".replace(",", ".")


def ubah(a, b):
    return (b - a) / a * 100.0


def ambil_data():
    d = {}
    j = json.loads((BUKTI / "ringkasan-kinerja.json").read_text())
    d["b"] = j["baseline"]
    d["o"] = j["optimasi"]

    m = baca("memori-vm.txt")
    d["memori"] = {}
    for nama in ("broker", "api", "dashboard", "logger", "sensor"):
        blok = re.search(rf"--- {nama} ---(.*?)(?=\n--- |\n=== SELESAI)", m, re.S).group(1)
        d["memori"][nama] = {
            "max": int(re.search(r"memory\.max:\s*(\d+)", blok).group(1)),
            "peak": int(re.search(r"memory\.peak:\s*(\d+)", blok).group(1)),
            "swap": int(re.search(r"memory\.swap\.current:\s*(\d+)", blok).group(1)),
            "oom": int(re.search(r"oom_kill\s+(\d+)", blok).group(1)),
            "user": re.search(r"User=(\S+)", blok).group(1),
        }
    d["swap_vm"] = int(re.search(r"^Swap:\s+(\d+)", m, re.M).group(1))
    d["mem_total"] = int(re.search(r"^Mem:\s+(\d+)", m, re.M).group(1))

    l = baca("log-disk.txt")
    d["log"] = {}
    for nama, ukuran in re.findall(r"Name=/(tani-[a-z]+).*?ukuran_log=(\d+) byte", l, re.S):
        d["log"][nama] = int(ukuran)
    d["api_log"] = int(re.search(r"(\d+) /tmp/tani/api\.log", l).group(1))
    d["logger_log"] = int(re.search(r"(\d+) /tmp/tani/logger\.log", l).group(1))
    d["metrics_api"] = json.loads(re.search(r"GET /api/metrics\n(\{.*?\})", l, re.S).group(1))
    d["metrics_logger"] = json.loads(re.search(r"GET logger /metrics\n(\{.*?\})", l, re.S).group(1))

    d["pulih"] = []
    for i in (1, 2, 3):
        t = baca(f"pemulihan-{i}.txt")
        d["pulih"].append({
            "trial": i,
            "baris": int(re.search(r"^baris_sebelum_backup=(\d+)", t, re.M).group(1)),
            "baru": int(re.search(r"^baris_baru_setelah_backup=(\d+)", t, re.M).group(1)),
            "rpo": float(re.search(r"^RPO_detik=([\d.]+)", t, re.M).group(1)),
            "rto": float(re.search(r"^RTO_detik=([\d.]+)", t, re.M).group(1)),
            "copy": float(re.search(r"^durasi_copy_restore_detik=([\d.]+)", t, re.M).group(1)),
            "sha": re.search(r"^sha256_cocok=(ya|tidak)", t, re.M).group(1),
            "cocok": re.search(r"^baris_hasil_restore=(\d+) baris_backup=(\d+) cocok=(ya|tidak)", t, re.M).group(3),
            "http": re.search(r"^health_api=(\w+) http_api=(\d+)", t, re.M).group(2),
            "tambah": int(re.search(r"bertambah (\d+)", t).group(1)),
        })

    p = baca("persistensi.txt")
    d["persist"] = {
        "sebelum": int(re.search(r"^baris_sebelum_down=(\d+)", p, re.M).group(1)),
        "sesudah": int(re.search(r"^baris_setelah_up=(\d+) selisih=(-?\d+)", p, re.M).group(1)),
        "selisih": int(re.search(r"^baris_setelah_up=(\d+) selisih=(-?\d+)", p, re.M).group(2)),
        "tanpa_auth": re.search(r"^tanpa_auth=(\d+)", p, re.M).group(1),
        "dengan_auth": re.search(r"^dengan_auth=(\d+)", p, re.M).group(1),
        "journal": re.search(r'"journal_mode":\s*"(\w+)"', p).group(1),
        "synchronous": re.search(r'"synchronous":\s*(\d+)', p).group(1),
        "sensor": re.search(r"^(\d+) node sensor mulai.*tls=(True|False)", p, re.M).group(1),
        "buffer": re.search(r'"buffer":\s*(\d+)', p).group(1),
    }

    d["ebpf"] = {}
    e = baca("ebpf-tren.txt")
    for nama, n in re.findall(r"^@\[([^\]]+)\]:\s*(\d+)$", e, re.M):
        d["ebpf"][nama] = int(n)
    d["bpftrace"] = re.search(r"bpftrace v([\d.]+)", e).group(1)
    assert abs(d["b"]["avg_throughput_msg_s"] - 49.341) < 0.01
    assert abs(d["o"]["avg_throughput_msg_s"] - 49.741) < 0.01
    assert d["b"]["avg_loss_pct"] == 0.0 and d["o"]["avg_loss_pct"] == 0.0
    assert abs(d["b"]["avg_disk_mib_jam"] - 23147.39) < 0.1
    assert abs(d["o"]["avg_disk_mib_jam"] - 2692.489) < 0.1
    assert abs(d["b"]["avg_lat_mean"] - 0.02367975) < 1e-6
    assert abs(d["o"]["avg_lat_mean"] - 0.01328493) < 1e-6
    assert d["memori"]["api"]["peak"] == 56520704
    assert d["memori"]["broker"]["peak"] == 21098496
    assert d["memori"]["logger"]["peak"] == 32972800
    assert d["memori"]["sensor"]["peak"] == 32059392
    assert d["memori"]["dashboard"]["peak"] == 15642624
    assert all(v["swap"] == 0 and v["oom"] == 0 for v in d["memori"].values())
    assert d["swap_vm"] == 0 and d["mem_total"] == 972
    assert d["log"]["tani-broker"] == 157328
    assert d["log"]["tani-api"] == 149 and d["log"]["tani-dashboard"] == 1446
    assert d["log"]["tani-logger"] == 290 and d["log"]["tani-sensor"] == 908
    assert d["api_log"] == 48229 and d["logger_log"] == 0
    assert [x["baris"] for x in d["pulih"]] == [54933, 55005, 55077]
    assert [x["baru"] for x in d["pulih"]] == [242, 245, 252]
    assert all(x["sha"] == "ya" and x["cocok"] == "ya" and x["http"] == "200" for x in d["pulih"])
    assert d["persist"]["sebelum"] == 55593 and d["persist"]["selisih"] == 0
    assert d["persist"]["tanpa_auth"] == "401" and d["persist"]["dengan_auth"] == "200"
    assert d["ebpf"]["python"] == 52 and d["ebpf"]["mosquitto"] == 48
    return d


D = ambil_data()


# ---------------------------------------------------------------- bantuan rakit

def isi_sel(cell, teks, ukuran=10, tebal=False):
    p = cell.paragraphs[0]
    for r in list(p.runs):
        r._r.getparent().remove(r._r)
    r = p.add_run(str(teks))
    r.font.size = Pt(ukuran)
    r.bold = tebal


def isi_sel_tautan(cell, url, ukuran=10):
    """Tulis satu hyperlink eksternal yang teksnya persis url."""
    p = cell.paragraphs[0]
    for child in list(p._p):
        if child.tag != qn("w:pPr"):
            p._p.remove(child)
    r_id = p.part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), r_id)
    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    color = OxmlElement("w:color")
    color.set(qn("w:val"), "0563C1")
    rPr.append(color)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(round(ukuran * 2))))
    rPr.append(sz)
    r.append(rPr)
    t = OxmlElement("w:t")
    t.text = url
    t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r.append(t)
    h.append(r)
    p._p.append(h)


def ganti_par(p, teks):
    runs = p.runs
    runs[0].text = teks
    for r in runs[1:]:
        r.text = ""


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


def gambar_jaga(d, path, lebar_cm, ket):
    dk.gambar(d, str(path), lebar_cm, ket)
    d.paragraphs[-2].paragraph_format.keep_with_next = True


def kode_jaga(d, teks, ukuran=8):
    """Blok kode utuh dalam satu halaman."""
    dk.kode(d, teks, ukuran=ukuran)
    d.paragraphs[-1].paragraph_format.keep_together = True


def tabel_jaga(d, header, baris, lebar=None, ukuran=8):
    """Tabel kecil yang tidak boleh terpotong antar halaman."""
    dk.tabel(d, header, baris, lebar=lebar, ukuran=ukuran)
    tabel = d.tables[-1]
    for row in tabel.rows[:-1]:
        for cell in row.cells:
            for par in cell.paragraphs:
                par.paragraph_format.keep_with_next = True


def siapkan_sampul(d):
    body = d.element.body
    for ch in list(body)[9:]:
        if ch.tag.endswith("}sectPr"):
            continue
        body.remove(ch)
    ganti_par(d.paragraphs[1], JUDUL)
    isi = [
        "C — IoT & Smart Farming",
        "Kelompok 1",
        "UAS final — Monograf, Artikel & Video Presentasi Final",
        VIDEO_TBP2,
        "Berkas TBP-2 10:58,3 tersedia; video final UAS dalam finalisasi, tautan YouTube menyusul",
        "Folder lokal proyek-uas/; repositori daring belum tersedia (belum ada remote git)",
    ]
    for i, teks in enumerate(isi):
        if i == 3:
            isi_sel_tautan(d.tables[0].rows[i].cells[1], teks, ukuran=10)
        else:
            isi_sel(d.tables[0].rows[i].cells[1], teks, ukuran=10)
    tabel_peran = d.tables[1]
    while len(tabel_peran.rows) > len(NAMA) + 1:
        tr = tabel_peran.rows[-1]._tr
        tr.getparent().remove(tr)
    for i, (peran, nama, nim) in enumerate(NAMA, start=1):
        isi_sel(tabel_peran.rows[i].cells[0], peran, ukuran=8.5)
        isi_sel(tabel_peran.rows[i].cells[1], nama, ukuran=9)
        isi_sel(tabel_peran.rows[i].cells[2], nim, ukuran=9)
        isi_sel(tabel_peran.rows[i].cells[3], HOST_VM, ukuran=9)


def pasang_kaki_dan_kepala(d):
    dk.nomor_halaman(d)
    for s in d.sections:
        p = s.header.paragraphs[0]
        p.text = ""
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = p.add_run("UAS Final — Monograf · Gateway Tani · Kelompok 1")
        r.font.size = Pt(8)
        r.italic = True


# ---------------------------------------------------------------- isi awal

ABSTRAK = (
    "Gateway IoT untuk smart farming harus menerima data banyak node, menyimpannya dengan aman, "
    "menyajikan dashboard, dan tetap pulih setelah gangguan. Monograf ini mendokumentasikan prototipe "
    "gateway-tani sebagai lima container Docker Compose di VM Linux Debian 12 dengan 2 vCPU dan "
    "972 MiB RAM tanpa swap. Pengujian membandingkan konfigurasi baseline, yaitu MQTT 1883 tanpa "
    "autentikasi, dengan konfigurasi optimasi yang memakai MQTT TLS 8883, autentikasi dan ACL, "
    "SQLite WAL, endpoint batch, buffer logger, serta pembatasan log. Beban 50 node selama 60 detik "
    "diulang tiga kali pada tiap kondisi. Optimasi mempertahankan throughput 49,74 pesan/detik dengan "
    "0% pesan hilang, menurunkan tulis disk VM dari 22,60 menjadi 2,63 GiB/jam atau 88,4%, dan "
    "menurunkan latensi HTTP rata-rata dari 23,7 menjadi 13,3 ms. Seluruh container berada di bawah "
    "batas cgroup dengan pemakaian swap 0 dan tanpa OOM. Uji pemulihan tiga trial menghasilkan RTO "
    "rata-rata 18,3 detik dan RPO 43,0 detik, dengan jumlah baris serta SHA-256 backup dan hasil "
    "restore identik. Lima temuan I-7 terverifikasi penuh, dua sebagian, satu belum ditangani, dan "
    "Secure Boot tidak dapat dimitigasi pada VM SeaBIOS. Demonstrasi eBPF opsional memakai bpftrace "
    "untuk menghitung syscall write per proses. Keterbatasan pengujian, termasuk perbedaan metode "
    "baseline dan optimasi, dijelaskan terbuka."
)


def abstrak(d):
    dk.h1(d, "Abstrak")
    dk.par(d, ABSTRAK)
    p = d.add_paragraph(style="Normal")
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("Kata kunci: ")
    r.bold = True
    p.add_run("gateway IoT, smart farming, Docker Compose, cgroup v2, MQTT TLS, SQLite WAL, eBPF")


def bab1(d):
    dk.h1(d, "Bab 1 Pendahuluan")
    dk.h2(d, "1.1 Latar Belakang")
    dk.par(d, (
        "Kelas C mata kuliah Sistem Operasi mengangkat tema IoT dan smart farming. Node sensor membaca "
        "suhu, kelembapan udara, kelembapan tanah, dan intensitas cahaya, lalu mengirimkannya ke gateway. "
        "Gateway menerima data banyak node, menyimpannya, menyajikan API dan dashboard, dan kelak "
        "mengendalikan pompa serta katup irigasi. Layanan seperti ini berjalan terus-menerus, sehingga "
        "setiap proses perlu dipisah, dibatasi sumber dayanya, dan disimpan pada media yang tidak hilang "
        "saat container dibuat ulang."))
    dk.par(d, (
        "TBP-1 menghasilkan rancangan dan integrasi awal lima container di VM uas-gateway. Integrasi "
        "tersebut membuktikan aliran data 12 node dan penyimpanan SQLite pada volume, tetapi belum "
        "menjawab tiga hal yang menjadi inti TBP-2. Pertama, berapa kinerja gateway saat dibebani 50 node "
        "dan bagaimana pengaruh optimasi penyimpanan serta logging. Kedua, seberapa cepat data dapat "
        "dipulihkan setelah basis data rusak. Ketiga, apakah temuan keamanan I-7 benar-benar tertutup dan "
        "terverifikasi, bukan hanya diklaim."))
    dk.par(d, (
        "Laporan ini memakai data dari VM yang sama pada 18 Desember 2026. Semua angka berasal dari "
        "transkrip perintah di bukti-tbp2/, bukan dari perkiraan. Pengujian diulang tiga kali untuk "
        "kinerja dan pemulihan. Bagian yang belum selesai, seperti unggahan dan temuan yang tidak "
        "dapat dimitigasi di VM, ditulis apa adanya pada Bab 4 dan Bab 5."))

    dk.h2(d, "1.2 Rumusan Masalah")
    nomor_butir(d, 1, (
        "Bagaimana kinerja gateway-tani pada beban 50 node sebelum dan sesudah optimasi penyimpanan, "
        "endpoint batch, buffer logger, dan pembatasan log, khususnya throughput, pesan hilang, latensi, "
        "serta tulis disk?"))
    nomor_butir(d, 2, (
        "Apakah pemakaian memori kelima container tetap di bawah batas cgroup v2 dan apakah swap "
        "benar-benar tidak terpakai selama pengujian?"))
    nomor_butir(d, 3, (
        "Seberapa cepat gateway pulih dari kerusakan basis data, berapa RTO dan RPO yang terukur, dan "
        "apakah data hasil restore identik dengan backup?"))
    nomor_butir(d, 4, (
        "Temuan I-7 mana yang dapat dimitigasi dan diverifikasi di VM, mana yang baru sebagian, dan mana "
        "yang tidak dapat diselesaikan pada lingkungan ini?"))
    nomor_butir(d, 5, (
        "Apa yang dapat ditunjukkan kajian tren sistem operasi, khususnya eBPF, untuk observabilitas "
        "gateway tanpa mengklaim sistem produksi?"))

    dk.h2(d, "1.3 Tujuan dan Metrik Keberhasilan")
    dk.par(d, (
        "Tujuan TBP-2 adalah menyelesaikan prototipe terintegrasi, mengukur kinerja baseline dan "
        "optimasi, menguji pemulihan serta persistensi, memverifikasi hardening, dan menyiapkan bahan "
        "presentasi. Tabel 1.1 merumuskan metrik yang dipakai pada laporan ini. Setiap metrik diukur "
        "sebelum dan sesudah perubahan, diulang minimal tiga kali, dan dilaporkan sebagai rata-rata."))
    ket_tabel(d, "Tabel 1.1 Metrik keberhasilan TBP-2, cara ukur, target, dan tempat hasil.")
    dk.tabel(d,
        ["Metrik", "Cara ukur", "Target", "Hasil"],
        [
            ["Throughput 50 node", "Logger /metrics: delta terima / durasi; 3 ulangan",
             "Terukur pada baseline dan optimasi", "49,34 → 49,74 pesan/detik"],
            ["Pesan hilang", "(terima − simpan efektif) / terima; buffer awal diperhitungkan",
             "0% atau dijelaskan", "0,00% pada kedua kondisi"],
            ["Tulis disk per jam", "/proc/diskstats sektor tulis × 512; 3 ulangan",
             "Turun setelah optimasi log", "22,60 → 2,63 GiB/jam (−88,4%)"],
            ["Memori di bawah cgroup", "memory.peak dan memory.max cgroup v2 tiap container",
             "Peak < limit; OOM 0", "Tertinggi 53,90 dari 128 MiB; OOM 0"],
            ["Swap", "free -m, /proc/swaps, memory.swap.current",
             "Tidak ada swap terpakai", "VM swap 0; swap.current 0"],
            ["RTO dan RPO", "Uji 3 trial: backup, data baru 30 detik, rusak, restore, verifikasi",
             "RTO dan RPO terukur; data utuh", "RTO 18,3 s; RPO 43,0 s; SHA cocok"],
            ["Temuan I-7", "Audit sebelum/sesudah dan uji akses",
             "≥5 temuan dimitigasi dan terverifikasi", "5 penuh, 2 sebagian, 1 belum"],
            ["Pengulangan", "Tiga ulangan untuk kinerja dan pemulihan",
             "Minimal 3", "3/3 untuk keduanya"],
            ["Video 10–12 menit", "Rekaman demo terminal full-frame, audio 78 bagian",
             "Tautan dapat diputar tanpa login", "10:58,3 (78 audio, 0 TTS); YouTube 19 Des 2026: https://youtu.be/1dimblinOpc"],
        ],
        lebar=[3.4, 6.2, 3.3, 3.6], ukuran=7.6)

    dk.h2(d, "1.4 Ruang Lingkup dan Batasan")
    dk.par(d, (
        "Ruang lingkup TBP-2 mencakup prototipe lima container di VM, pengukuran kinerja 50 node, "
        "memori dan swap, uji pemulihan RTO/RPO, persistensi volume, hardening minimal lima temuan "
        "I-7, kajian tren sistem operasi, serta laporan, salindia, dan naskah video. Pengujian "
        "dilakukan di satu VM dengan sumber daya terbatas, sehingga hasilnya menggambarkan lingkungan "
        "uji ini dan bukan benchmark perangkat keras produksi."))
    dk.par(d, (
        "Baseline dan optimasi tidak memakai beban yang identik. Baseline memakai MQTT 1883 tanpa TLS "
        "dan tanpa autentikasi, sedangkan optimasi memakai TLS 8883, autentikasi, ACL, dan endpoint "
        "batch. Beban optimasi justru lebih berat dari sisi kriptografi dan autentikasi. Perbedaan ini "
        "disebut sebagai batasan pembandingan pada Subbab 3.5 dan 4.6. Saya tidak mengklaim bahwa "
        "seluruh selisih kinerja berasal dari satu perubahan kode."))
    dk.par(d, (
        "Video presentasi TBP-2 sudah diunggah ke YouTube pada 19 Desember 2026 dan tautannya "
        "tercantum di sampul sebagai video draft: https://youtu.be/1dimblinOpc. Video final UAS "
        "7–10 menit masih difinalkan; berkas build TBP-2 bersuara 10:58,3 tersedia sebagai bahan, "
        "tetapi bukan video final UAS. Repositori daring, notulen final, dan lembar kontribusi "
        "bertanda tangan belum ada. Artikel ilmiah 10 halaman dan monograf ini sudah selesai "
        "dirakit; unggahan Drive dan LMS untuk keduanya belum dilakukan. Video TBP-2 bersuara "
        "berdurasi 10:58,3 (658,333 dtk = intro 22,700 + video dasar 635,600), berukuran 42.811.762 B (40,8 MiB), "
        "dengan narasi 635,600 dtk; video dasar berukuran 32.927.965 B (31,4 MiB). Demo A, B, dan C "
        "berupa rekaman terminal full-frame asli tanpa header, footer, label, maupun overlay. "
        "Ketiganya direkam ulang pada 19 Desember 2026 pukul 23.54–23.58 WIB, sehingga "
        "perintah date di terminal menampilkan 2026-12-19 (19 Desember 2026), sedangkan data uji laporan "
        "bertanggal 18 Desember 2026. Komposisi audio 78 bagian = 45 rekaman asli + 33 klon: "
        "29 bagian Dendy (20 rekaman asli + 9 klon Cartesia), 29 bagian Azkal (25 rekaman asli + "
        "4 klon Pocket TTS), dan 20 klon Sangga (Pocket TTS). Tidak ada bagian TTS lama, jadi ini "
        "bukan semua rekaman asli. Verifikasi build: semua_segmen_muat, "
        "audio_final_tidak_terpotong, dan final_di_bawah_720 bernilai true; semua atempo 1,000. "
        "Unggahan Drive terakhir dilakukan 19 Desember 2026 sebelum build final terbaru dan demo "
        "baru; build final 10:58,3 dengan demo full-frame ini, laporan terbaru, dan berkas "
        "terkait belum diunggah ulang ke Drive. LMS belum diunggah."))
    ket_tabel(d, "Tabel 1.2 Status deliverable UAS pada saat monograf ini dirakit.")
    dk.tabel(d,
        ["Deliverable", "Status", "Catatan"],
        [
            ["Prototipe lima container", "Selesai", "VM uas-gateway, stack sehat"],
            ["Uji kinerja baseline vs optimasi", "Selesai", "3 ulangan tiap kondisi, 50 node"],
            ["Uji memori dan swap", "Selesai", "cgroup v2, tanpa OOM"],
            ["Uji pemulihan RTO/RPO", "Selesai", "3 trial, SHA-256 cocok"],
            ["Uji persistensi", "Selesai", "down tanpa -v, data tetap"],
            ["Hardening I-7", "Sebagian", "5 penuh, 2 sebagian, 1 belum, 1 tidak dapat"],
            ["Kajian tren SO dan eBPF", "Selesai", "Demo opsional 5 detik"],
            ["Monograf UAS Bab 1–6", "Selesai", "Dokumen ini; 25–40 halaman"],
            ["Artikel ilmiah UAS", "Selesai", "10 hlm, 21 rujukan, 7 tabel, 2 gambar"],
            ["Salindia dan naskah video", "Selesai", "PPTX, pratinjau PDF, dan naskah tersedia"],
            ["Video presentasi TBP-2 (10–12 menit)", "Selesai", "10:58,3; 42.811.762 B (40,8 MiB); 78 audio (45 asli + 33 klon), 0 TTS; demo full-frame; YouTube 19 Des 2026: https://youtu.be/1dimblinOpc"],
            ["Video final UAS (7–10 menit)", "Dalam finalisasi", catatan_video_uas()],
            ["Unggahan Google Drive", "Sebagian", "Arsip terakhir 19 Des 2026 (30 berkas saat itu, rclone check); build final 10:58,3 + demo full-frame + laporan terbaru belum diunggah ulang"],
            ["Unggahan LMS", "Belum", "Belum diunggah; menunggu berkas final kelompok"],
            ["Lembar kontribusi dan administrasi", "Draf", catatan_kontribusi()],
        ],
        lebar=[5.6, 3.2, 7.0], ukuran=8.2)

    dk.h2(d, "1.5 Sistematika Penulisan")
    dk.par(d, (
        "Bab 2 berisi landasan teori dan tren sistem operasi. Bab 3 menjelaskan metode, arsitektur, "
        "konfigurasi, hardening, dan prosedur ukur. Bab 4 menyajikan hasil kinerja, memori, log, "
        "pemulihan, persistensi, hardening, eBPF, validitas, dan etika. Bab 5 membahas tren serta "
        "keterbatasan, lalu Bab 6 berisi kesimpulan, saran, dan status luaran. Daftar pustaka dan "
        "lampiran berada di bagian akhir."))

    dk.h2(d, "1.6 Tindak Lanjut dan Perbaikan pasca-Peninjauan P15")
    dk.par(d, (
        "Tidak ada catatan umpan balik P15 yang tersimpan sebagai berkas di folder proyek ini. "
        "Subbab ini karena itu tidak merekonstruksi isi umpan balik, melainkan mencatat perbaikan "
        "yang benar-benar terlacak pada berkas dan README setelah presentasi TBP-2."))
    nomor_butir(d, 1, (
        "Demo A, B, dan C direkam ulang pada 19 Desember 2026 pukul 23.54–23.58 WIB sebagai "
        "rekaman terminal full-frame asli, tanpa header, footer, label, atau overlay. Perintah "
        "date di terminal menampilkan 2026-12-19, sedangkan data uji laporan bertanggal "
        "18 Desember 2026; perbedaan ini dinyatakan terbuka."))
    nomor_butir(d, 2, (
        "Seluruh audio video diganti dengan suara anggota: 78 bagian terdiri atas 45 rekaman asli "
        "dan 33 klon suara anggota (Dendy 20 asli + 9 klon Cartesia, Azkal 25 asli + 4 klon "
        "Pocket TTS, Sangga 20 klon Pocket TTS). Tidak ada lagi bagian edge-tts."))
    nomor_butir(d, 3, (
        "Subtitle Bahasa Indonesia disusun untuk 78 cue dan disimpan sebagai "
        "dokumen/TBP-2_Subtitle_Kelompok1.srt. Subtitle ini belum diunggah ke YouTube Studio."))
    nomor_butir(d, 4, (
        "Artikel ilmiah IMRaD 10 halaman diselesaikan dengan 21 rujukan, 7 tabel, dan 2 gambar; "
        "angkanya dibaca dari bukti-tbp2/ dan diverifikasi terhadap laporan TBP-2."))
    nomor_butir(d, 5, (
        "Dokumen ini difinalkan sebagai monograf UAS: label tahap pada sampul dan header diganti, "
        "status luaran pada Tabel 1.2, Tabel 6.1, dan Tabel L.5 diperbarui, pernyataan penggunaan "
        "AI dilengkapi nama, NIM, dan tanggal, serta lembar kontribusi diarahkan ke berkas per "
        "anggota."))
    dk.par(d, (
        "Perbaikan di atas dapat diperiksa pada README dan berkas terkait. Tidak ada klaim bahwa "
        "seluruh umpan balik P15 sudah dipenuhi, karena isi umpan balik tidak tersedia sebagai "
        "catatan tertulis di proyek ini."))

# ---------------------------------------------------------------- Bab 2–6

def bab2(d):
    dk.h1(d, "Bab 2 Landasan Teori", halaman_baru=True)
    dk.par(d, (
        "Bab ini menghubungkan lima kepingan pasca-UTS dengan keputusan teknis gateway-tani. "
        "Kepingan #8 dan #9 membahas memori virtual, kepingan #10 membahas sistem berkas dan "
        "penyimpanan, kepingan #11 membahas virtualisasi dan container, kepingan #12 membahas "
        "keamanan, dan kepingan #13 membahas sistem operasi perangkat. Setiap konsep dipakai untuk "
        "menjelaskan mengapa batas, volume, dan lapisan keamanan dipilih seperti pada Bab 3."))

    dk.h2(d, "2.1 Memori Virtual, Paging, dan Batas cgroup (I-5 dan I-6)")
    dk.par(d, (
        "Sistem operasi memberi setiap proses ruang alamat virtual yang dipetakan MMU ke halaman "
        "fisik. Demand paging memuat halaman saat pertama disentuh, sedangkan page replacement "
        "memilih halaman yang dapat dipindahkan ke swap ketika memori fisik menipis (Silberschatz "
        "et al., 2018. Tanenbaum dan Bos, 2023). Node mikrokontroler tanpa MMU tidak memiliki "
        "mekanisme ini dan harus mengatur alamat serta ukuran task secara statis. Gateway Linux "
        "berada di sisi lain karena memiliki MMU, tetapi sumber daya VM hanya 972 MiB dan tanpa swap."))
    dk.par(d, (
        "Container tidak menjalankan kernel kedua. Isolasi memorinya ditegakkan cgroup v2 pada kernel "
        "yang sama. Berkas memory.max adalah batas keras untuk memori yang ditagih ke cgroup, "
        "memory.swap.max membatasi swap, dan memory.events mencatat jumlah oom_kill (Linux Kernel "
        "Documentation, n.d.-a). Bila memori anonim melewati batas dan tidak ada halaman yang dapat "
        "direklamasi, kernel memilih korban OOM di cgroup tersebut. Pada I-6, jumlah frame dan strategi "
        "penggantian menentukan page fault. Pada gateway ini, jumlah frame fisik tetap dan swap nol, "
        "sehingga ukuran working set tiap layanan harus lebih kecil dari memory.max."))
    dk.par(d, (
        "Pengukuran memakai memory.peak dan memory.current, bukan hanya persentase docker stats. "
        "Docker stats mengambil sampel berkala, sehingga puncak singkat dapat terlewat. Nilai "
        "memory.peak disimpan cgroup sejak container dibuat dan menjadi bukti konservatif untuk "
        "menunjukkan bahwa layanan tetap di bawah batas."))

    dk.h2(d, "2.2 Sistem Berkas, Volume, dan Konsistensi SQLite (K-4)")
    dk.par(d, (
        "ext4 memakai journal untuk menjaga konsistensi metadata setelah gangguan dan extent untuk "
        "mengalokasikan blok secara bersambung (Linux Kernel Documentation, n.d.-b). Pada node fisik, "
        "K-4 memilih F2FS di kartu SD dan memisahkan partisi data dari root read-only untuk mengurangi "
        "kerusakan akibat penulisan log (K-4 Kelompok 1, 2026). Di VM gateway, media fisiknya adalah "
        "qcow2 di atas ext4 /dev/vda1. Prinsip yang dibawa tetap sama, yaitu root filesystem dibuat "
        "read-only dan hanya data serta log yang memang perlu ditulis yang mendapat volume atau tmpfs."))
    dk.par(d, (
        "Named volume Docker berada di luar writable layer container. Menghapus container tidak "
        "menghapus volume kecuali operator menjalankan perintah dengan flag penghapusan volume. "
        "Berkas tani.db tetap berada di volume tani-data saat container dibuat ulang. Sebaliknya, "
        "berkas di tmpfs hilang ketika container berhenti. Log aplikasi karena itu disimpan di tmpfs "
        "dengan rotasi, sedangkan data sensor disimpan di volume."))
    dk.par(d, (
        "SQLite bukan sistem berkas, melainkan pustaka basis data berbasis satu berkas. Mode rollback "
        "journal menulis halaman lama ke journal sebelum mengubah berkas utama. Mode WAL menambahkan "
        "perubahan ke berkas -wal dan memindahkannya ke basis data saat checkpoint. WAL memungkinkan "
        "pembaca berjalan bersamaan dengan satu penulis (SQLite, n.d.-a). PRAGMA synchronous=NORMAL "
        "mengurangi jumlah fsync dibandingkan FULL. Pada WAL, integritas basis data tetap terjaga, "
        "tetapi transaksi terakhir dapat hilang bila daya putus sebelum checkpoint (SQLite, n.d.-a)."))
    dk.par(d, (
        "Salinan berkas yang sedang ditulis tidak otomatis konsisten karena sebagian data masih di "
        "berkas WAL. SQLite menyediakan backup API yang membaca snapshot konsisten saat basis data "
        "dipakai (SQLite, n.d.-b). Skrip backup_db.py memakai API tersebut, lalu menjalankan "
        "wal_checkpoint(TRUNCATE) pada salinan dan menghitung SHA-256. Uji pemulihan pada Bab 4 "
        "memakai salinan ini."))

    dk.h2(d, "2.3 Virtualisasi, Container, dan Compose (K-5)")
    dk.par(d, (
        "QEMU/KVM menjalankan VM uas-gateway sebagai mesin virtual dengan kernel Debian 12 sendiri. "
        "Akselerasi /dev/kvm membuat instruksi tamu dijalankan di atas dukungan virtualisasi prosesor. "
        "Container di dalam VM berbagi kernel tamu tersebut, tetapi memiliki namespace untuk tampilan "
        "proses, jaringan, dan berkas serta cgroup untuk batas sumber daya. K-5 menunjukkan bahwa "
        "container lebih ringan dari VM karena tidak mengulang boot dan tidak menjalankan kernel kedua "
        "(K-5 Kelompok 1, 2026). Rancangan ini memakai dua tingkat isolasi itu, yaitu satu VM untuk "
        "batas host dan lima container untuk pemisahan layanan."))
    dk.par(d, (
        "Docker Compose mendefinisikan lima layanan, jaringan bridge, volume, secret, dan healthcheck "
        "dalam satu berkas. Nama layanan menjadi nama DNS di jaringan internal, misalnya broker dan "
        "api. Hanya port dashboard yang dipublikasikan ke host VM. Port broker dan API tetap berada "
        "di jaringan internal sehingga tidak dapat dijangkau dari luar VM lewat antarmuka host."))

    dk.h2(d, "2.4 Keamanan Sistem Operasi dan Hardening (I-7)")
    dk.par(d, (
        "Hardening mengurangi permukaan serangan dan membatasi dampak bila satu kontrol gagal. "
        "Prinsipnya adalah hak istimewa minimum, pemisahan akses, enkripsi transport, dan pencatatan "
        "yang cukup untuk investigasi (Silberschatz et al., 2018). Audit I-7 menemukan sembilan "
        "masalah pada gateway awal, termasuk broker MQTT yang menerima koneksi anonim dan tanpa ACL, "
        "dashboard tanpa login, dashboard berjalan sebagai root, tidak ada firewall, SSH masih longgar, "
        "Secure Boot tidak aktif, dan tidak ada pemantauan serangan (I-7, 2026)."))
    dk.par(d, (
        "MQTT mendukung autentikasi pengguna, ACL topik, dan TLS di atas TCP (OASIS, 2019. Eclipse "
        "Mosquitto, n.d.). Pada rancangan ini broker hanya membuka listener 8883 dengan sertifikat, "
        "allow_anonymous false, password_file, dan acl_file. Pengguna sensor hanya dapat menulis ke "
        "tani/sensor/+, sedangkan logger membaca tani/sensor/+ dan topik uptime broker. Sertifikat klien "
        "memvalidasi sertifikat broker yang ditandatangani CA lokal."))
    dk.par(d, (
        "Layer host memakai UFW dengan kebijakan deny incoming. SSH hanya memakai kunci publik, menolak "
        "login root, membatasi MaxAuthTries, dan menonaktifkan X11 serta TCP forwarding. Container "
        "berjalan sebagai user non-root, root filesystem read-only, cap_drop ALL, dan "
        "no-new-privileges. Secure Boot menuntut rantai kepercayaan firmware dan tidak dapat diaktifkan "
        "dari dalam VM yang memakai firmware SeaBIOS. Temuan itu dicatat sebagai batas lingkungan, "
        "bukan sebagai kontrol yang sudah selesai."))

    dk.h2(d, "2.5 Sistem Operasi Perangkat dan MQTT (K-6)")
    dk.par(d, (
        "FreeRTOS dan Zephyr adalah RTOS untuk perangkat dengan sumber daya terbatas. FreeRTOS "
        "menyediakan kernel kecil dengan task berprioritas, queue, dan semaphore (FreeRTOS, n.d.). "
        "Zephyr menyediakan kernel modular, device tree, Kconfig, serta subsistem yang dapat dipilih "
        "sesuai papan dan kebutuhan keamanan (Zephyr Project, n.d.). Linux tertanam membutuhkan SoC "
        "dengan MMU dan RAM lebih besar, tetapi memberi proses, driver, dan tooling yang lebih lengkap."))
    dk.par(d, (
        "MQTT memisahkan penerbit dan pelanggan melalui broker dan topik hierarkis. QoS 0 mengirim "
        "tanpa konfirmasi, QoS 1 menjamin pesan tiba setidaknya sekali sehingga duplikat mungkin "
        "terjadi, dan QoS 2 menjamin tepat sekali dengan pertukaran lebih panjang (OASIS, 2019). "
        "Simulator node memakai QoS 1 karena kehilangan satu bacaan dianggap lebih buruk daripada "
        "kemungkinan duplikat. Logger saat ini belum melakukan deduplikasi berdasarkan ID pesan, "
        "sehingga sifat at-least-once itu dicatat sebagai keterbatasan."))
    dk.par(d, (
        "Simulator tani-sensor menjalankan satu thread dan satu koneksi MQTT per node. Pada papan "
        "nyata, node dengan RAM ratusan KiB tidak mungkin memakai thread Python sebanyak itu. Simulator "
        "mewakili pola lalu lintas, ukuran payload, dan jumlah node, bukan konsumsi memori firmware. "
        "Karena itu angka perangkat pada laporan ini menggambarkan beban gateway, bukan kebutuhan RAM "
        "atau CPU Zephyr pada node."))

    dk.h2(d, "2.6 Tren Observabilitas eBPF")
    dk.par(d, (
        "Tren yang dipilih dari materi pertemuan 15 adalah observabilitas berbasis eBPF. eBPF "
        "menjalankan program terverifikasi di kernel yang dipasang ke tracepoint atau kprobe dan "
        "menyimpan hasil di map (Gregg, 2019; Linux Kernel Documentation, n.d.-c). Program dapat "
        "menghitung syscall, waktu proses, atau peristiwa jaringan tanpa mengubah kode aplikasi. "
        "Pada 2025–2026, pendekatan ini banyak dipakai untuk diagnosa kinerja Linux, tetapi tetap "
        "membutuhkan hak istimewa dan pengukuran overhead sebelum dipakai di produksi."))
    dk.par(d, (
        "Gateway edge cocok menjadi objek kajian karena sumber dayanya terbatas dan penulisan disk "
        "sulit diatribusikan hanya dari docker stats. bpftrace dapat menghitung syscall write per nama "
        "proses dengan satu tracepoint. Demo lima detik pada Bab 4 memakai fasilitas ini untuk "
        "menunjukkan atribusi awal. Demo tersebut bukan sensor produksi dan tidak dipakai untuk "
        "menentukan angka kinerja utama."))


def bab3(d):
    dk.h1(d, "Bab 3 Rancangan Sistem", halaman_baru=True)
    dk.h2(d, "3.1 Arsitektur")
    dk.par(d, (
        "Rancangan mengikuti rantai host → VM → container → volume → perangkat klien. Host "
        "menjalankan QEMU/KVM dengan akselerasi /dev/kvm. VM uas-gateway memakai Debian 12, kernel "
        "6.1.0-58-cloud-amd64, 2 vCPU, 972 MiB RAM, swap 0, dan disk qcow2 10 GiB. Docker CE 29.10.2 "
        "dan Compose v5.8.1 dipasang di dalam VM. Seluruh layanan proyek berjalan dalam satu jaringan "
        "bridge Compose."))
    dk.par(d, (
        "tani-sensor mengirim JSON ke tani-broker pada topik tani/sensor/<node> dengan QoS 1. Pada "
        "kondisi final, koneksi sensor memakai TLS 8883 dan kredensial sensor. tani-broker meneruskan "
        "pesan ke tani-logger yang berlangganan tani/sensor/+. Logger mengumpulkan bacaan lalu mengirim "
        "satu HTTP POST berisi larik ke /api/sensor/batch pada tani-api. API menyimpan baris ke SQLite "
        "di /data/tani.db. tani-dashboard menjalankan nginx pada port 8080, meminta basic auth, dan "
        "mem-proxy /api/ ke tani-api."))
    dk.par(d, (
        "Hanya port 8080 yang dipublikasikan ke host VM. SSH 22 tetap diperlukan untuk administrasi. "
        "UFW menolak koneksi masuk lain. Broker 8883 dan API 5000 hanya dapat dijangkau dari jaringan "
        "container. Pada host pengembangan, hostfwd 28081 → VM 8080 dipakai untuk mengakses dashboard. "
        "Gambar 3.1 merangkum komponen, batas sumber daya, volume, dan arah data."))
    gambar_jaga(d, os.path.join(GAMBAR, "arsitektur-tbp2.png"), 15.4,
                "Gambar 3.1 Arsitektur gateway-tani final: host, VM uas-gateway, lima container, "
                "volume, port, dan perangkat klien.")

    dk.h2(d, "3.2 Alokasi Sumber Daya")
    dk.par(d, (
        "Batas CPU dan memori ditetapkan pada deploy.resources.limits. Compose meneruskannya "
        "sebagai batas cgroup v2. Total batas CPU adalah 1,50 inti dari 2 vCPU, sedangkan total batas "
        "memori 384 MiB dari 972 MiB RAM guest. Tabel 3.1 merinci alokasi, user, dan media simpan."))
    ket_tabel(d, "Tabel 3.1 Alokasi CPU, memori, user, dan penyimpanan tiap container.")
    dk.tabel(d,
        ["Container", "Image", "CPU", "Memori", "User", "Volume dan tmpfs"],
        [
            ["tani-broker", "eclipse-mosquitto:2", "0,25", "64 MiB", "1883:1883",
             "broker-data, broker-log, konfigurasi ro"],
            ["tani-api", "gateway-tani-api:1", "0,50", "128 MiB", "tani",
             "tani-data:/data, tani-backup:/backup, tmpfs /tmp 8 MB"],
            ["tani-dashboard", "gateway-tani-dashboard:1", "0,25", "64 MiB", "101:101",
             "tmpfs nginx 16+1+4 MB"],
            ["tani-logger", "gateway-tani-logger:1", "0,25", "64 MiB", "mqttlogger",
             "tmpfs /tmp 8 MB"],
            ["tani-sensor", "gateway-tani-sensor:1", "0,25", "64 MiB", "nodesensor",
             "tmpfs /tmp 8 MB"],
        ],
        lebar=[2.5, 4.6, 1.3, 1.7, 2.4, 4.1], ukuran=8.0)
    dk.par(d, (
        "Setiap container memakai read_only: true, cap_drop ALL, dan no-new-privileges. Hanya path "
        "yang benar-benar ditulis yang mendapat volume atau tmpfs. API memperoleh batas terbesar "
        "karena memuat SQLite, ThreadingHTTPServer, dan proses backup. Sensor memperoleh batas sama "
        "dengan layanan lain, meskipun saat uji beban 50 node dijalankan sebagai container tambahan "
        "sensor-load dengan batas 0,25 CPU dan 64 MiB."))

    dk.h2(d, "3.3 Rancangan Penyimpanan (K-4)")
    dk.par(d, (
        "VM memakai satu partisi root ext4 /dev/vda1 berukuran 9,7 GiB. Empat named volume "
        "menyimpan data yang harus bertahan, yaitu tani-data untuk basis data, tani-backup untuk "
        "salinan, broker-data untuk persistensi Mosquitto, dan broker-log. tani-data dipasang ke "
        "/data pada tani-api. tani-backup dipasang ke /backup dan hanya ditulis oleh skrip backup "
        "atas nama user tani. Di host, volume berada di /var/lib/docker/volumes/."))
    dk.par(d, (
        "Basis data berisi tabel node, pembacaan, aktuator, dan log_kendali. Aliran 50 node pada "
        "interval 1 detik menghasilkan sekitar 50 baris per detik. SQLite dijalankan dengan "
        "journal_mode=WAL, synchronous=NORMAL, timeout 10 detik, dan busy_timeout 5000 ms. Nilai WAL "
        "dan synchronous dapat diverifikasi lewat /api/metrics. Berkas -wal dan -shm adalah bagian "
        "dari state basis data dan tidak boleh disalin terpisah tanpa prosedur SQLite."))
    dk.par(d, (
        "backup_db.py memakai sqlite3.Connection.backup untuk membuat salinan online, menjalankan "
        "wal_checkpoint(TRUNCATE) pada salinan, lalu mencetak jumlah baris, ukuran, durasi, dan "
        "SHA-256. Rancangan menerima target RTO ≤ 15 menit dan RPO ≤ 1 jam untuk backup terjadwal. "
        "Uji pemulihan memakai jendela 30 detik untuk mempercepat percobaan, sehingga RPO yang terukur "
        "menggambarkan jarak backup ke gangguan pada percobaan itu, bukan interval backup produksi."))
    dk.par(d, (
        "Log Docker memakai driver json-file dengan max-size 1m dan max-file 1 untuk setiap layanan. "
        "Log aplikasi API dan logger ditulis ke /tmp/tani di tmpfs dan dirotasi oleh "
        "RotatingFileHandler dengan batas 256 KiB dan dua cadangan. nginx menonaktifkan access_log. "
        "Dengan demikian, pertumbuhan log tetap terbatas dan sebagian besar log tidak menyentuh disk "
        "VM."))

    dk.h2(d, "3.4 Lapisan Perangkat — Elaborasi K-6 (Kepingan #13)")
    dk.par(d, (
        "Lapisan perangkat mengikuti rekomendasi K-6. Zephyr dipilih untuk node sensor baru karena "
        "kernel, device tree, dan subsistemnya dapat dikonfigurasi per papan. FreeRTOS tetap cocok "
        "untuk node dengan RAM sangat kecil atau yang terikat SDK vendor. Linux tertanam dipakai di "
        "gateway karena menuntut MMU, jaringan, dan penyimpanan yang lebih lengkap (K-6 Kelompok 1, "
        "2026). Tabel 3.2 membandingkan ketiganya."))
    ket_tabel(d, "Tabel 3.2 Perbandingan FreeRTOS, Zephyr, dan Linux tertanam untuk lapisan perangkat proyek.")
    dk.tabel(d,
        ["Aspek", "FreeRTOS", "Zephyr", "Linux tertanam"],
        [
            ["Penjadwalan", "Task preemptive berprioritas, queue, semaphore",
             "Thread berprioritas, IPC, device tree, Kconfig",
             "Proses terisolasi, scheduler Linux, PREEMPT_RT opsional"],
            ["Memori", "RAM statis atau heap terbatas, allocator dipilih saat konfigurasi",
             "Pool dan heap kernel, subsistem dipilih saat build",
             "Virtual memory, page cache, butuh MMU dan RAM lebih besar"],
            ["Keamanan dan pembaruan", "Permukaan kecil, isolasi MPU pada port tertentu, OTA sendiri",
             "Isolasi memori, secure boot, crypto, OTA melalui stack produk",
             "Izin matang, tooling patch luas, banyak komponen dirawat"],
            ["Peran di proyek", "Node sangat hemat atau terikat SDK vendor",
             "Rekomendasi utama node sensor baru", "Gateway tepi: broker, dashboard, penyimpanan"],
        ],
        lebar=[2.9, 4.5, 4.5, 4.5], ukuran=7.9)
    dk.par(d, (
        "Karena tidak ada papan mikrokontroler fisik, node disimulasikan container tani-sensor. "
        "Mode reguler menjalankan 12 thread N01–N12 dengan interval 2 detik. Uji beban menambahkan "
        "container sensor-load berisi 50 node virtual dengan interval 1 detik. Setiap node memakai "
        "koneksi MQTT sendiri, QoS 1, keepalive 30 detik, dan payload JSON berisi node, zona, suhu, "
        "kelembapan_udara, kelembapan_tanah, cahaya, serta waktu_node."))
    dk.par(d, (
        "Protokol dan izin mengikuti kondisi final. Node menulis ke tani/sensor/<id> melalui TLS 8883. "
        "ACL membatasi sensor hanya ke topik tulisnya, logger hanya membaca tani/sensor/+ dan "
        "$SYS/broker/uptime. Pembaruan firmware node pada papan nyata direncanakan memakai image ganda "
        "bertanda tangan dengan rollback. Pada simulator, pembaruan berarti membangun ulang image "
        "Docker lalu menjalankan ulang service tanpa menyentuh volume data. Batas sumber daya node "
        "fisik tetap puluhan hingga ratusan KiB, sehingga konsumsi thread Python pada simulator tidak "
        "boleh dibaca sebagai kebutuhan firmware."))

    dk.h2(d, "3.5 Rencana Pengujian")
    dk.par(d, (
        "Pengujian TBP-2 mengukur kondisi baseline dan kondisi optimasi. Baseline adalah stack TBP-1 "
        "yang memakai MQTT 1883 tanpa TLS dan tanpa autentikasi, tanpa WAL, tanpa batas log, dan tanpa "
        "hardening container. Optimasi memakai TLS 8883, autentikasi dan ACL, WAL, endpoint batch, "
        "buffer logger, batas log, serta kontrol keamanan container. Perbedaan ini disengaja untuk "
        "menguji sistem final, tetapi membuat baseline dan optimasi tidak hanya berbeda pada satu "
        "variabel. Tabel 3.3 merumuskan skenario, metrik, target, dan jumlah pengulangan."))
    ket_tabel(d, "Tabel 3.3 Rencana pengujian TBP-2, metrik, target, dan pengulangan.")
    dk.tabel(d,
        ["Skenario", "Cara ukur", "Metrik dan target", "Ulang"],
        [
            ["Beban 50 node", "Logger /metrics, /api/metrics, /proc/diskstats, docker stats tiap 5 detik",
             "Throughput, pesan hilang 0%, tulis disk per jam, latensi HTTP rata-rata dan ekor", "3× tiap kondisi"],
            ["Memori dan swap", "cgroup v2 memory.max, memory.peak, memory.events, memory.swap.current, free -m",
             "Peak di bawah batas, swap 0, oom_kill 0", "1× setelah beban, 5 container"],
            ["Pemulihan basis data", "backup online, tulis 30 detik, timpa tani.db 4096 byte acak, restore, SHA-256",
             "RTO dan RPO terukur, jumlah baris dan SHA cocok", "3 trial"],
            ["Persistensi volume", "compose down tanpa -v, compose up, hitung baris, cek auth",
             "Selisih baris 0, volume tetap, auth 401/200", "1×"],
            ["Hardening I-7", "audit sebelum/sesudah, ss, ufw, sshd -T, docker inspect, uji akses",
             "Minimal 5 temuan dimitigasi dan terverifikasi", "1× sebelum, 1× sesudah"],
            ["Kajian tren eBPF", "bpftrace tracepoint sys_enter_write selama 5 detik",
             "Hitungan syscall write per proses sebagai demo", "1× opsional"],
        ],
        lebar=[2.9, 6.0, 5.6, 1.9], ukuran=7.8)
    dk.par(d, (
        "Pengujian kinerja memakai sensor-load 50 node, interval 1 detik, dan durasi ukur 60 detik. "
        "Setiap kondisi diulang tiga kali. Latensi diukur dari 10 permintaan /api/status dan 10 "
        "permintaan /api/data per ulangan melalui nginx. Uji pemulihan memakai tiga trial dengan jeda "
        "30 detik data baru setelah backup. Uji hardening membandingkan audit pukul 06:24 WIB dengan "
        "audit setelah perubahan pukul 06:45 WIB."))

    dk.h2(d, "3.6 Bukti Integrasi Awal TBP-1")
    dk.par(d, (
        "TBP-1 sudah membuktikan bahwa lima container dapat berjalan bersama dan aliran data mencapai "
        "SQLite di volume. Bukti diambil 18 Desember 2026 pukul 05:30 WIB pada VM yang sama. Stack "
        "ketika itu masih memakai broker 1883 anonim dan dashboard tanpa login. Bukti ini menjadi titik "
        "awal, bukan kondisi final. Tabel 3.4 merangkum angka yang relevan."))
    ket_tabel(d, "Tabel 3.4 Ringkasan bukti integrasi awal TBP-1 pada VM uas-gateway.")
    dk.tabel(d,
        ["Aspek", "Hasil TBP-1", "Kaitan ke TBP-2"],
        [
            ["Layanan", "5/5 Up, 3 healthy", "Prototipe dilanjutkan dengan kontrol keamanan"],
            ["Aliran data", "5.628 → 5.808 baris dalam 30 detik, +180", "Menjadi dasar uji beban 50 node"],
            ["Volume", "tani-data di /dev/vda1 ext4, tani.db 462.848 byte", "Diuji persistensi dan pemulihan"],
            ["Batas cgroup", "384 MiB total, API 128 MiB, lainnya 64 MiB", "Diukur peak dan OOM pada beban 50 node"],
            ["Keamanan", "MQTT anonim, dashboard 200 tanpa login", "Menjadi baseline audit I-7"],
        ],
        lebar=[2.4, 7.0, 7.0], ukuran=8.2)
def bab4(d):
    b, o = D["b"], D["o"]
    dk.h1(d, "Bab 4 Hasil dan Pembahasan", halaman_baru=True)
    dk.h2(d, "4.1 Implementasi Akhir")
    dk.par(d, (
        "Implementasi akhir mempertahankan lima layanan TBP-1, tetapi mengubah jalur data dan kontrol "
        "keamanan. Sensor mengirim ke broker TLS 8883 dengan kredensial dan ACL. Logger menerima "
        "tani/sensor/+, menampung bacaan, lalu mengirim larik ke /api/sensor/batch. API menulis satu "
        "transaksi untuk satu larik. Dashboard berada di belakang nginx dengan basic auth dan "
        "mem-proxy /api/ ke API. Tabel 4.1 merangkum perubahan yang dapat diverifikasi dari berkas "
        "konfigurasi dan transkrip."))
    ket_tabel(d, "Tabel 4.1 Perubahan implementasi dari baseline TBP-1 ke kondisi optimasi TBP-2.")
    dk.tabel(d,
        ["Aspek", "Baseline TBP-1", "Optimasi TBP-2", "Bukti"],
        [
            ["Transport MQTT", "Listener 1883, tanpa TLS", "Listener 8883, TLS 1.2, CA lokal",
             "mosquitto.conf, audit 06:45"],
            ["Autentikasi MQTT", "allow_anonymous true", "false, password_file, ACL per pengguna",
             "uji anonim gagal, akses sah berhasil"],
            ["Jalur tulis", "Satu POST per bacaan", "Batch 25 bacaan atau 1000 ms",
             "logger_mqtt.py, /metrics"],
            ["SQLite", "Rollback journal, synchronous default", "WAL, synchronous=NORMAL, busy_timeout 5000 ms",
             "/api/metrics, uji persistensi"],
            ["Log", "json-file tanpa batas, log aplikasi tanpa rotasi", "max-size 1m, max-file 1, rotasi 256 KiB",
             "log-disk.txt"],
            ["Container", "Sebagian berjalan sebagai root", "Non-root, read-only, cap_drop ALL, no-new-privileges",
             "docker inspect, audit sesudah"],
            ["Host", "Tanpa firewall, SSH longgar", "UFW deny incoming, SSH key-only, root login ditolak",
             "ufw status, sshd -T"],
        ],
        lebar=[3.0, 4.4, 5.0, 4.0], ukuran=7.8)
    dk.par(d, (
        "Potongan konfigurasi broker yang menentukan keamanan transport dan akses adalah sebagai berikut. "
        "Nama berkas secret dipasang oleh Compose dari conf/certs dan conf/mqtt. Isi kredensial tidak "
        "ditampilkan pada laporan."))
    kode_jaga(d, (
        "per_listener_settings true\n"
        "listener 8883\n"
        "allow_anonymous false\n"
        "password_file /run/secrets/mqtt_passwd\n"
        "acl_file /run/secrets/mqtt_acl\n"
        "certfile /run/secrets/broker_crt\n"
        "keyfile /run/secrets/broker_key\n"
        "tls_version tlsv1.2"), ukuran=7.6)
    dk.par(d, (
        "Sisi logger memakai batch dan buffer. Batch_size 25 dan flush_ms 1000 berarti logger mengirim "
        "larik ketika 25 bacaan terkumpul atau setelah satu detik, mana yang lebih dulu. Nilai ini "
        "mengurangi jumlah transaksi SQLite dan request HTTP tanpa menahan data terlalu lama. "
        "Pengaturan tersebut terlihat pada environment container dan diuji lewat /metrics."))
    kode_jaga(d, (
        "BATCH_SIZE=25\n"
        "FLUSH_MS=1000\n"
        "TANI_URL=http://api:5000/api/sensor/batch\n"
        "MQTT_PORT=8883\n"
        "MQTT_TLS=1\n"
        "MQTT_QOS=1"), ukuran=7.6)
    dk.par(d, (
        "Dashboard memakai nginx 1.27 dengan auth_basic dan proxy /api/. Endpoint /healthz tetap "
        "terbuka untuk healthcheck, sedangkan halaman utama dan API memerlukan kredensial. nginx "
        "berjalan sebagai UID 101, bukan root. Access log dimatikan agar setiap request dashboard tidak "
        "menambah tulis disk. Header versi server belum disembunyikan, sehingga F-08 belum ditutup "
        "sebagai temuan tersendiri."))

    dk.h2(d, "4.2 Kinerja, Memori, dan Log")
    dk.par(d, (
        "Uji beban menjalankan 50 node virtual dengan interval 1 detik selama 60 detik. Setiap kondisi "
        "diulang tiga kali. Baseline dijalankan lebih dahulu pada 06:36–06:40 WIB, optimasi pada "
        "06:46–06:50 WIB. Urutan ini tidak diacak, sehingga cache dan kondisi host dapat memengaruhi "
        "selisih. Throughput dihitung dari delta jumlah pesan yang diterima logger dibagi durasi, dengan "
        "buffer awal diperhitungkan agar pesan yang belum tersimpan tidak dihitung hilang. Tulis disk "
        "diambil dari /proc/diskstats /dev/vda1, yang mencakup seluruh VM, bukan hanya berkas basis data."))
    ket_tabel(d, "Tabel 4.2 Perbandingan kinerja baseline dan optimasi, rata-rata tiga ulangan.")
    dk.tabel(d,
        ["Metrik", "Baseline", "Optimasi", "Perubahan", "Catatan"],
        [
            ["Throughput (pesan/detik)", koma(b["avg_throughput_msg_s"]), koma(o["avg_throughput_msg_s"]),
             "+" + koma(ubah(b["avg_throughput_msg_s"], o["avg_throughput_msg_s"]), 2) + "%",
             "Mendekati 50 pesan/detik"],
            ["Pesan hilang", "0,00%", "0,00%", "0,00 poin", "Tidak ada kegagalan sensor"],
            ["Tulis disk per 60 detik (MiB)", koma(b["avg_disk_mib"]), koma(o["avg_disk_mib"]),
             koma(ubah(b["avg_disk_mib"], o["avg_disk_mib"]), 1) + "%", "Statistik seluruh /dev/vda1"],
            ["Tulis disk per jam (GiB)", koma(b["avg_disk_mib_jam"] / 1024, 2),
             koma(o["avg_disk_mib_jam"] / 1024, 2),
             koma(ubah(b["avg_disk_mib_jam"], o["avg_disk_mib_jam"]), 1) + "%", "Ekstrapolasi dari jendela 60 detik"],
            ["Latensi rata-rata (ms)", koma(b["avg_lat_mean"] * 1000, 1),
             koma(o["avg_lat_mean"] * 1000, 1),
             koma(ubah(b["avg_lat_mean"], o["avg_lat_mean"]), 1) + "%", "20 request per ulangan"],
            ["Latensi median (ms)", koma(b["avg_lat_median"] * 1000, 1),
             koma(o["avg_lat_median"] * 1000, 1),
             "+" + koma(ubah(b["avg_lat_median"], o["avg_lat_median"]), 1) + "%", "Nilai tengah hampir sama"],
            ["Latensi maksimum (ms)", koma(max(x["lat_max"] for x in b["runs"]) * 1000, 1),
             koma(max(x["lat_max"] for x in o["runs"]) * 1000, 1),
             koma(ubah(max(x["lat_max"] for x in b["runs"]), max(x["lat_max"] for x in o["runs"])), 1) + "%",
             "Ekor baseline 342 ms hilang"],
            ["CPU API rata-rata", koma(b["avg_cpu_tani-api"], 2) + "%", koma(o["avg_cpu_tani-api"], 2) + "%",
             koma(ubah(b["avg_cpu_tani-api"], o["avg_cpu_tani-api"]), 1) + "%", "docker stats 5 detik"],
            ["CPU logger rata-rata", koma(b["avg_cpu_tani-logger"], 2) + "%", koma(o["avg_cpu_tani-logger"], 2) + "%",
             koma(ubah(b["avg_cpu_tani-logger"], o["avg_cpu_tani-logger"]), 1) + "%", "Batch dan buffer"],
        ],
        lebar=[4.0, 3.1, 3.1, 2.6, 3.6], ukuran=7.6)
    dk.par(d, (
        "Throughput kedua kondisi hampir sama, yaitu 49,34 dan 49,74 pesan/detik. Nilai ini masuk akal "
        "karena beban yang ditawarkan adalah 50 node × 1 pesan/detik. Optimasi tidak menambah kapasitas "
        "jaringan, tetapi menjaga throughput sambil menurunkan tulis disk. Tulis disk turun dari 391,49 "
        "MiB per jendela menjadi 45,08 MiB, atau 22,60 menjadi 2,63 GiB per jam. Penurunan 88,4% ini "
        "konsisten dengan WAL, batch, buffer, dan batas log, tetapi tidak dapat dipisahkan menjadi "
        "kontribusi masing-masing pada rancangan pengujian ini."))
    dk.par(d, (
        "Latensi rata-rata turun dari 23,7 menjadi 13,3 ms. Penurunan terutama berasal dari hilangnya "
        "ekor 342,3 ms pada baseline. Median justru sedikit naik dari 12,6 menjadi 13,1 ms, sehingga "
        "request biasa tidak menjadi lebih cepat secara berarti. Angka ini menunjukkan bahwa optimasi "
        "lebih banyak mengurangi outlier dan variasi, bukan mempercepat setiap request. CPU API turun "
        "dari 10,04% menjadi 5,05%, sedangkan CPU logger turun dari 5,26% menjadi 1,08%. Beban sensor "
        "naik dari 1,56% menjadi 2,14% karena TLS dan autentikasi."))
    gambar_jaga(d, os.path.join(GAMBAR, "kinerja-tbp2.png"), 15.8,
                "Gambar 4.1 Perbandingan throughput, tulis disk, dan latensi baseline versus optimasi. "
                "Grafik dihitung dari ringkasan-kinerja.json.")

    dk.par(d, (
        "Pemakaian memori diukur setelah beban dengan cgroup v2. Tabel 4.3 memakai memory.peak, yaitu "
        "puncak sejak container dibuat, bukan sampel docker stats yang dapat melewatkan lonjakan. "
        "Seluruh container berada di bawah memory.max. Nilai memory.swap.current dan oom_kill bernilai "
        "nol pada kelima container."))
    ket_tabel(d, "Tabel 4.3 Puncak memori cgroup v2 setelah beban 50 node.")
    m = D["memori"]
    total_peak = sum(v["peak"] for v in m.values())
    total_max = sum(v["max"] for v in m.values())
    dk.tabel(d,
        ["Container", "Batas (MiB)", "Peak (MiB)", "Peak/batas", "swap.current", "oom_kill"],
        [
            ["tani-broker", koma(m["broker"]["max"] / 1048576, 0), koma(m["broker"]["peak"] / 1048576),
             koma(m["broker"]["peak"] / m["broker"]["max"] * 100, 1) + "%", "0", "0"],
            ["tani-api", koma(m["api"]["max"] / 1048576, 0), koma(m["api"]["peak"] / 1048576),
             koma(m["api"]["peak"] / m["api"]["max"] * 100, 1) + "%", "0", "0"],
            ["tani-dashboard", koma(m["dashboard"]["max"] / 1048576, 0), koma(m["dashboard"]["peak"] / 1048576),
             koma(m["dashboard"]["peak"] / m["dashboard"]["max"] * 100, 1) + "%", "0", "0"],
            ["tani-logger", koma(m["logger"]["max"] / 1048576, 0), koma(m["logger"]["peak"] / 1048576),
             koma(m["logger"]["peak"] / m["logger"]["max"] * 100, 1) + "%", "0", "0"],
            ["tani-sensor", koma(m["sensor"]["max"] / 1048576, 0), koma(m["sensor"]["peak"] / 1048576),
             koma(m["sensor"]["peak"] / m["sensor"]["max"] * 100, 1) + "%", "0", "0"],
            ["Total", koma(total_max / 1048576, 0), koma(total_peak / 1048576),
             koma(total_peak / total_max * 100, 1) + "%", "0", "0"],
        ],
        lebar=[3.2, 2.7, 2.7, 2.4, 3.0, 2.2], ukuran=8.0)
    dk.par(d, (
        "API memiliki peak tertinggi, 53,90 dari 128 MiB atau 42,1%. Logger memakai 31,45 dari 64 MiB "
        "atau 49,1%, sensor 30,57 dari 64 MiB atau 47,8%, broker 20,12 dari 64 MiB atau 31,4%, dan "
        "dashboard 14,92 dari 64 MiB atau 23,3%. Total peak 150,96 dari 384 MiB atau 39,3%. free -m "
        "pada waktu yang sama menunjukkan 972 MiB total, 485 MiB used, 529 MiB buff/cache, 487 MiB "
        "available, dan Swap 0. Tidak ada bukti tekanan memori yang menyebabkan OOM. Karena swap VM "
        "nol, kernel tidak dapat memindahkan halaman anonim ke disk. Page cache dapat direklamasi, "
        "tetapi working set anonim yang melewati batas akan berisiko OOM."))
    dk.par(d, (
        "Batas cgroup pada tabel adalah batas container, bukan batas VM. Angka total 384 MiB sengaja "
        "menyisakan ruang untuk kernel, Docker, page cache, dan proses host VM. Peak total yang jauh di "
        "bawah batas menunjukkan bahwa beban 50 node belum menekan alokasi memori sampai batas. Hasil "
        "ini tidak boleh dibaca sebagai jaminan untuk 500 node atau payload yang jauh lebih besar."))

    dk.par(d, (
        "Log dan disk diukur setelah optimasi pada 06:53 WIB. Tabel 4.4 menunjukkan ukuran log "
        "container dan log aplikasi. Angka ini adalah snapshot, bukan deret waktu. Fungsinya "
        "menunjukkan bahwa batas dan rotasi benar-benar aktif, bukan menghitung kontribusi log terhadap "
        "penurunan tulis disk secara terpisah."))
    ket_tabel(d, "Tabel 4.4 Ukuran log dan konfigurasi penyimpanan setelah optimasi.")
    dk.tabel(d,
        ["Objek", "Ukuran atau konfigurasi", "Implikasi"],
        [
            ["json-file tani-broker", ribuan(D["log"]["tani-broker"]) + " byte, max-size 1m, max-file 1",
             "Batas satu berkas dan satu rotasi"],
            ["json-file tani-api", ribuan(D["log"]["tani-api"]) + " byte", "Stdout API sangat kecil"],
            ["json-file tani-dashboard", ribuan(D["log"]["tani-dashboard"]) + " byte", "Access log nginx dimatikan"],
            ["json-file tani-logger", ribuan(D["log"]["tani-logger"]) + " byte", "Logger tidak menulis stdout per pesan"],
            ["json-file tani-sensor", ribuan(D["log"]["tani-sensor"]) + " byte", "Sensor mencatat ringkasan, bukan tiap bacaan"],
            ["api.log di tmpfs", ribuan(D["api_log"]) + " byte, rotasi 256 KiB × 2", "Tidak menyentuh disk VM"],
            ["logger.log di tmpfs", ribuan(D["logger_log"]) + " byte", "Berkas kosong saat snapshot"],
            ["SQLite", D["metrics_api"]["journal_mode"].upper() + ", synchronous=" + str(D["metrics_api"]["synchronous"]),
             "WAL aktif, checkpoint mengatur pertumbuhan -wal"],
        ],
        lebar=[4.0, 7.0, 5.4], ukuran=7.8)
    dk.par(d, (
        "Snapshot menunjukkan log container terbesar hanya 157.328 byte pada broker, sedangkan "
        "api.log 48.229 byte dan logger.log 0 byte. Dengan max-size 1m dan max-file 1, satu layanan "
        "tidak dapat menumbuhkan json-file tanpa batas. Log aplikasi di tmpfs juga dibatasi rotasi. "
        "Kebijakan ini mengurangi risiko disk penuh, tetapi konsekuensinya log lama cepat hilang. "
        "Untuk audit keamanan jangka panjang, log perlu dikirim ke host atau sistem log terpusat "
        "sebelum rotasi menghapusnya."))
    gambar_jaga(d, os.path.join(GAMBAR, "bukti-kinerja-tbp2.png"), 11.2,
                "Gambar 4.2 Render transkrip uji kinerja optimasi ulangan 1. VM tidak memiliki desktop, "
                "sehingga gambar dibuat dari bukti-tbp2/kinerja-optimasi-1.txt.")

    dk.h2(d, "4.3 Pemulihan dan Persistensi")
    dk.par(d, (
        "Uji pemulihan menjalankan tiga trial. Pada tiap trial, skrip membuat backup online, mencatat "
        "waktu, membiarkan sensor menulis sekitar 30 detik, lalu menimpa 4096 byte pertama tani.db "
        "dengan data acak dan menghapus berkas -wal serta -shm. API dihentikan, salinan backup "
        "dipulihkan ke volume, container dinyalakan, dan skrip memeriksa jumlah baris, SHA-256, respons "
        "HTTP, serta pertumbuhan baris baru. RPO dihitung dari akhir backup sampai gangguan. RTO "
        "dihitung dari gangguan sampai API sehat dan hasil restore terverifikasi."))
    ket_tabel(d, "Tabel 4.5 Hasil tiga trial pemulihan basis data.")
    rows = []
    for x in D["pulih"]:
        rows.append([
            str(x["trial"]), ribuan(x["baris"]), str(x["baru"]),
            koma(x["rpo"], 3) + " s", koma(x["rto"], 3) + " s",
            koma(x["copy"], 3) + " s", "SHA cocok, HTTP " + x["http"]
        ])
    dk.tabel(d,
        ["Trial", "Baris backup", "Baru setelah backup", "RPO", "RTO", "Copy/restore", "Verifikasi"],
        rows, lebar=[1.2, 2.8, 2.6, 2.5, 2.5, 2.6, 1.8], ukuran=7.8)
    rpo_avg = sum(x["rpo"] for x in D["pulih"]) / len(D["pulih"])
    rto_avg = sum(x["rto"] for x in D["pulih"]) / len(D["pulih"])
    copy_avg = sum(x["copy"] for x in D["pulih"]) / len(D["pulih"])
    dk.par(d, (
        f"Rata-rata RPO adalah {koma(rpo_avg, 3)} detik dan RTO {koma(rto_avg, 3)} detik. Salinan "
        f"berisi {ribuan(D['pulih'][0]['baris'])} sampai {ribuan(D['pulih'][-1]['baris'])} baris, "
        f"sedangkan data baru yang hilang setelah restore adalah 242–252 baris. Waktu copy/restore "
        f"rata-rata {koma(copy_avg, 3)} detik. Ketiga trial menghasilkan jumlah baris dan SHA-256 yang "
        "cocok, API membalas HTTP 200, dan 36 baris baru masuk setelah restart. RPO 43 detik bukan "
        "interval backup produksi. Nilai itu adalah jarak dari backup ke gangguan pada percobaan dengan "
        "jeda 30 detik. Jika backup dijadwalkan setiap jam, RPO teoretis mengikuti jadwal tersebut dan "
        "harus diuji ulang."))
    gambar_jaga(d, os.path.join(GAMBAR, "bukti-pemulihan-tbp2.png"), 11.0,
                "Gambar 4.3 Render transkrip uji pemulihan trial 1. Gambar dibuat dari "
                "bukti-tbp2/pemulihan-1.txt karena VM tidak memiliki desktop.")
    dk.par(d, (
        "RTO 18,3 detik masuk akal untuk basis data kecil di volume lokal. Salinan yang dipulihkan "
        "hanya beberapa MiB dan tidak melewati jaringan. Pada basis data produksi yang lebih besar, "
        "RTO akan didominasi waktu menyalin, startup, dan verifikasi. Uji ini juga tidak menghapus "
        "volume, tidak mematikan VM, dan tidak merusak berkas sistem. Skenario yang diuji adalah "
        "kerusakan logis pada tani.db, bukan kehilangan seluruh disk atau kegagalan host."))

    dk.par(d, (
        "Uji persistensi menjalankan compose down tanpa flag -v, lalu compose up. Operasi ini menghapus "
        "container dan jaringan, tetapi mempertahankan named volume. Tabel 4.6 merangkum hasilnya."))
    ket_tabel(d, "Tabel 4.6 Hasil uji persistensi volume dan autentikasi dashboard.")
    p = D["persist"]
    dk.tabel(d,
        ["Pemeriksaan", "Sebelum", "Sesudah", "Kesimpulan"],
        [
            ["Jumlah baris pembacaan", ribuan(p["sebelum"]), ribuan(p["sesudah"]), "Selisih " + str(p["selisih"]) + " baris"],
            ["Volume", "4 volume", "4 volume", "tani-data, tani-backup, broker-data, broker-log tetap"],
            ["Dashboard tanpa kredensial", "-", p["tanpa_auth"], "Akses ditolak"],
            ["Dashboard dengan kredensial", "-", p["dengan_auth"], "Akses diterima"],
            ["Mode SQLite", "-", p["journal"].upper() + ", synchronous=" + p["synchronous"], "WAL tetap aktif"],
            ["Sensor", "-", p["sensor"] + " koneksi TLS", "Sensor reconnect setelah restart"],
            ["Buffer logger", "-", p["buffer"] + " pesan", "Buffer terbatas, bukan antrean tak terbatas"],
        ],
        lebar=[4.6, 3.3, 3.3, 5.0], ukuran=8.0)
    dk.par(d, (
        "Tidak ada baris yang hilang setelah container dibuat ulang. Hasil ini membuktikan pemisahan "
        "siklus hidup container dan volume. Data tetap berada di tani-data karena volume tidak "
        "dihapus. Sebaliknya, log di tmpfs memang hilang saat container berhenti. Dashboard menolak "
        "akses tanpa kredensial dengan 401 dan menerima kredensial dengan 200. Sensor membuka 12 "
        "koneksi TLS setelah restart, dan logger memiliki buffer 7 pesan pada saat pemeriksaan."))

    dk.h2(d, "4.4 Hardening Sebelum dan Sesudah")
    dk.par(d, (
        "Audit keamanan dijalankan dua kali. Audit sebelum perubahan pada 06:24 WIB mencatat kondisi "
        "TBP-1. Hardening dijalankan pukul 06:45 WIB, lalu audit sesudah pada waktu yang sama. "
        "Pemeriksaan mencakup listener MQTT, publish dan subscribe anonim, akses TLS dengan kredensial, "
        "password salah, dashboard tanpa dan dengan auth, identitas container, read-only rootfs, "
        "cap_drop, security_opt, sshd -T, UFW, grup docker, dan batas log. Tabel 4.7 memetakan sembilan "
        "temuan I-7 ke bukti sebelum dan sesudah."))
    ket_tabel(d, "Tabel 4.7 Status hardening sembilan temuan I-7 setelah perubahan.")
    dk.tabel(d,
        ["ID", "Temuan", "Sebelum", "Mitigasi", "Bukti sesudah", "Status"],
        [
            ["F-01", "MQTT anonim, tanpa password dan ACL",
             "allow_anonymous true, publish/subscribe anonim berhasil",
             "allow_anonymous false, password_file, ACL per pengguna",
             "Anonim gagal, password salah ditolak, akses logger TLS berhasil", "Tuntas"],
            ["F-02", "MQTT dan dashboard tanpa enkripsi transport",
             "Listener 1883, TLS 8883 tertutup, dashboard HTTP",
             "MQTT TLS 1.2 di 8883, sertifikat CA lokal, dashboard tetap HTTP di belakang auth",
             "Sensor 12 koneksi TLS, 8883 terbuka di jaringan internal", "Sebagian"],
            ["F-03", "Dashboard tanpa autentikasi",
             "/ dan /api/status membalas 200 tanpa login",
             "nginx auth_basic, endpoint healthz tetap terbuka",
             "Tanpa kredensial 401, dengan kredensial 200", "Tuntas"],
            ["F-04", "Dashboard berjalan sebagai root",
             "Proses nginx dan start.sh sebagai root",
             "UID 101, read-only, cap_drop ALL, no-new-privileges",
             "docker inspect User=101:101, Readonly=true, CapDrop=[ALL]", "Tuntas"],
            ["F-05", "Tanpa firewall, port terbuka lebar",
             "iptables ACCEPT, 22/1883/8080 wildcard",
             "UFW deny incoming, hanya 22 dan 8080, broker/API tidak dipublikasikan",
             "ufw status active, ss hanya 22 dan 8080 di host", "Tuntas"],
            ["F-06", "Secure Boot tidak aktif, firmware legacy",
             "SeaBIOS, tidak ada rantai boot terukur",
             "Tidak dapat diaktifkan dari dalam VM",
             "qemu SeaBIOS, tidak ada efivars", "Tidak dapat di VM"],
            ["F-07", "Konfigurasi SSH longgar dan user di grup docker",
             "MaxAuthTries 6, root login without-password, X11/TCP forwarding aktif",
             "MaxAuthTries 3, PermitRootLogin no, password no, X11/TCP forwarding no, user keluar grup docker",
             "sshd -T sesuai, id dendy tanpa grup docker", "Tuntas"],
            ["F-08", "Information disclosure",
             "Header server Python, /data mengembalikan riwayat, tanpa security header",
             "Auth dan limit API mengurangi paparan, header versi serta security header belum diatur",
             "nginx masih menampilkan versi, F-08 belum ditutup", "Belum"],
            ["F-09", "Tanpa rate limit, log keamanan, dan IDS",
             "connection_messages false, dashboard log off",
             "connection_messages true, log notice, rotasi API, belum ada rate limit/IDS",
             "Log koneksi ada, tetapi tidak ada alert atau IDS", "Sebagian"],
        ],
        lebar=[1.0, 3.0, 3.1, 3.6, 3.7, 1.9], ukuran=7.2)
    dk.par(d, (
        "Lima temuan dinyatakan tuntas, yaitu F-01, F-03, F-04, F-05, dan F-07. Dua temuan sebagian, "
        "yaitu F-02 karena dashboard masih HTTP dan F-09 karena belum ada rate limit atau IDS. F-08 "
        "belum ditutup sebagai temuan tersendiri. F-06 tidak dapat dimitigasi di dalam VM SeaBIOS. "
        "Status ini sengaja tidak dibulatkan menjadi “semua beres”. Audit juga menunjukkan bahwa "
        "pengguna dendy sudah keluar dari grup docker, tetapi masih memakai sudo untuk menjalankan "
        "Docker. Pemisahan hak itu mengurangi akses langsung ke socket Docker, bukan menghapus "
        "kemampuan administrator."))
    gambar_jaga(d, os.path.join(GAMBAR, "bukti-hardening-tbp2.png"), 11.2,
                "Gambar 4.4 Potongan transkrip audit keamanan sesudah hardening. Gambar adalah potongan "
                "bukti-tbp2/keamanan-sesudah.txt, bukan tangkapan layar desktop.")

    dk.h2(d, "4.5 Demonstrasi eBPF")
    dk.par(d, (
        "Demonstrasi eBPF memakai bpftrace 0.17.0 dan tracepoint syscalls:sys_enter_write selama lima "
        "detik. Program menghitung jumlah syscall write per nama proses. Tabel 4.8 menunjukkan hasil "
        "yang tercatat. Hitungan ini adalah sampel, bukan total syscall seluruh sistem dan bukan "
        "pengganti pengukuran tulis disk pada Tabel 4.2."))
    ket_tabel(d, "Tabel 4.8 Hitungan syscall write per proses dari demo bpftrace lima detik.")
    total_ebpf = sum(D["ebpf"].values())
    dk.tabel(d,
        ["Proses", "Write tercatat", "Proporsi", "Peran", "Catatan"],
        [
            ["python", str(D["ebpf"]["python"]), koma(D["ebpf"]["python"] / total_ebpf * 100, 1) + "%",
             "API, logger, dan sensor", "Termasuk beberapa proses Python"],
            ["mosquitto", str(D["ebpf"]["mosquitto"]), koma(D["ebpf"]["mosquitto"] / total_ebpf * 100, 1) + "%",
             "Broker MQTT", "Termasuk log koneksi"],
            ["containerd", str(D["ebpf"]["containerd"]), koma(D["ebpf"]["containerd"] / total_ebpf * 100, 1) + "%",
             "Runtime container", "Aktivitas metadata"],
            ["dockerd", str(D["ebpf"]["dockerd"]), koma(D["ebpf"]["dockerd"] / total_ebpf * 100, 1) + "%",
             "Docker daemon", "Aktivitas kontrol"],
            ["containerd-shim", str(D["ebpf"]["containerd-shim"]),
             koma(D["ebpf"]["containerd-shim"] / total_ebpf * 100, 1) + "%", "Shim container", "Aktivitas proses"],
        ],
        lebar=[3.4, 3.0, 2.6, 3.2, 3.4], ukuran=8.0)
    dk.par(d, (
        "Python mencatat 52 write, mosquitto 48, containerd 24, dockerd 11, dan containerd-shim 9. "
        "Angka ini menunjukkan bahwa atribusi per proses dapat dilakukan tanpa mengubah aplikasi. "
        "Demo belum memisahkan write ke tani.db, log, socket, dan pipe. Untuk itu diperlukan probe "
        "yang lebih spesifik pada berkas atau tracepoint yang tepat. Overhead bpftrace juga belum "
        "diukur, sehingga demo ini tidak boleh dijalankan terus-menerus di gateway produksi tanpa uji "
        "beban tambahan."))
    gambar_jaga(d, os.path.join(GAMBAR, "bukti-ebpf-tbp2.png"), 11.4,
                "Gambar 4.5 Render transkrip demo bpftrace lima detik. Gambar dibuat dari "
                "bukti-tbp2/ebpf-tren.txt.")

    dk.h2(d, "4.6 Validitas dan Etika")
    dk.par(d, (
        "Semua perintah dijalankan di VM milik kelompok. Tidak ada data pribadi, data lahan nyata, atau "
        "kredensial produksi yang dipakai. Nilai sensor dihasilkan simulator. Gambar bukti adalah render "
        "PIL dari berkas transkrip, bukan tangkapan layar desktop, karena VM tidak memiliki lingkungan "
        "grafis. Gambar 4.4 juga merupakan potongan transkrip, bukan rekaman satu layar yang utuh. "
        "Keterangan ini diperlukan agar pembaca tidak menyimpulkan bahwa bukti lebih kuat daripada "
        "berkas aslinya."))
    dk.par(d, (
        "Validitas internal pengukuran dibatasi oleh urutan pengujian yang tetap, durasi 60 detik, tiga "
        "ulangan, dan satu VM. Baseline dijalankan lebih dahulu, sehingga cache dan kondisi host dapat "
        "berbeda. /proc/diskstats mencakup seluruh VM, termasuk Docker dan log, sehingga tidak hanya "
        "mengukur SQLite. Latensi diukur melalui localhost dan nginx, bukan melalui jaringan lahan. "
        "Uji pemulihan memakai kerusakan logis 4096 byte, bukan kehilangan disk fisik. eBPF hanya demo "
        "lima detik. Temuan-temuan ini membatasi generalisasi, tetapi tidak membatalkan perbandingan "
        "relatif pada lingkungan yang sama."))
    dk.par(d, (
        "Validitas eksternal lebih terbatas. Hasil 50 node tidak dapat langsung diekstrapolasi ke ratusan "
        "node, jaringan seluler, atau kartu SD yang aus. QoS 1 juga memberi kemungkinan duplikat karena "
        "logger belum memakai ID pesan untuk deduplikasi. Sertifikat dan kredensial pada repositori "
        "adalah nilai demo. Berkas private key broker masih 0644 di host karena bind mount "
        "mempertahankan permission, sehingga deployment nyata perlu memakai secret dengan ownership "
        "yang benar. Temuan ini dicatat sebagai pekerjaan lanjutan, bukan disembunyikan."))

def bab5(d):
    b, o = D["b"], D["o"]
    dk.h1(d, "Bab 5 Pembahasan", halaman_baru=True)
    dk.h2(d, "5.1 Analisis Hasil")
    dk.par(d, (
        "Hasil yang paling penting bukan kenaikan throughput, karena throughput memang dibatasi beban "
        "50 pesan/detik. Hasil pentingnya adalah gateway dapat mempertahankan throughput 49,74 "
        "pesan/detik tanpa kehilangan pesan sambil menurunkan tulis disk 88,4%. Pada sistem yang "
        "berjalan terus-menerus, tulis disk adalah biaya yang terus bertambah dan memperpendek umur "
        "media. Penurunan dari 22,60 menjadi 2,63 GiB/jam berarti sekitar 19,97 GiB lebih sedikit per "
        "jam, atau sekitar 479 GiB lebih sedikit per hari bila beban dipertahankan. Angka ekstrapolasi "
        "ini hanya ilustrasi, bukan hasil pengujian 24 jam."))
    ket_tabel(d, "Tabel 5.1 Ringkasan jawaban terhadap lima rumusan masalah.")
    dk.tabel(d,
        ["No", "Pertanyaan", "Jawaban ringkas", "Bukti utama"],
        [
            ["1", "Kinerja 50 node sebelum dan sesudah optimasi",
             "Throughput 49,34 → 49,74 pesan/detik, hilang 0%, tulis disk −88,4%, latensi rata-rata 23,7 → 13,3 ms",
             "Tabel 4.2, Gambar 4.1–4.2"],
            ["2", "Memori dan swap",
             "Peak tertinggi 53,90 dari 128 MiB, total 150,96 dari 384 MiB, swap 0, OOM 0",
             "Tabel 4.3, memori-vm.txt"],
            ["3", "Pemulihan dan RTO/RPO",
             "RTO 18,255 s, RPO 43,047 s, 242–252 baris hilang, SHA dan jumlah baris cocok",
             "Tabel 4.5, Gambar 4.3"],
            ["4", "Hardening I-7",
             "5 tuntas, 2 sebagian, 1 belum, 1 tidak dapat dimitigasi di VM",
             "Tabel 4.7, Gambar 4.4"],
            ["5", "Kajian tren eBPF",
             "Atribusi syscall write per proses dapat dilakukan tanpa mengubah aplikasi",
             "Tabel 4.8, Gambar 4.5"],
        ],
        lebar=[0.8, 4.8, 6.2, 4.0], ukuran=7.8)
    dk.par(d, (
        "Penurunan tulis disk dapat dijelaskan oleh beberapa mekanisme yang bekerja bersama. Mode "
        "rollback journal menulis halaman lama ke journal sebelum halaman baru masuk ke berkas utama. "
        "Mode WAL menambahkan frame perubahan ke -wal dan memindahkannya saat checkpoint, sehingga "
        "satu transaksi tidak perlu menulis dua salinan halaman ke dua berkas. Batch 25 bacaan "
        "mengurangi jumlah commit. Buffer logger mengurangi jumlah request HTTP. Batas json-file dan "
        "rotasi log mencegah pertumbuhan log tanpa batas. Karena semua perubahan diterapkan bersama, "
        "laporan ini tidak memisahkan kontribusi masing-masing faktor. Uji ablasi dengan satu variabel "
        "per kondisi diperlukan untuk klaim kausal yang lebih kuat."))
    dk.par(d, (
        "Latensi menunjukkan pola yang berbeda dari throughput. Median hampir tidak berubah, dari 12,6 "
        "menjadi 13,1 ms, sedangkan rata-rata turun karena ekor 342,3 ms pada baseline tidak muncul lagi. "
        "Pada baseline, dua dari tiga ulangan memiliki request sekitar 341–342 ms. Pada optimasi, "
        "maksimum ketiga ulangan hanya 14,5–18,1 ms. Saya tidak dapat memastikan apakah outlier baseline "
        "disebabkan checkpoint, commit, cold cache, atau gangguan host karena tidak ada trace per request. "
        "Yang dapat disimpulkan adalah variasi ekor jauh lebih kecil pada kondisi optimasi, dan request "
        "tipikal tidak mengalami percepatan besar."))
    dk.par(d, (
        "Memori tidak menjadi bottleneck pada beban ini. API adalah container dengan peak tertinggi, "
        "53,90 dari 128 MiB, diikuti logger 31,45 dari 64 MiB dan sensor 30,57 dari 64 MiB. Total peak "
        "150,96 dari 384 MiB batas. Nilai ini menunjukkan headroom, bukan konsumsi rata-rata. Docker "
        "stats pada snapshot 06:53 menunjukkan angka yang lebih rendah karena sampel diambil setelah "
        "beban, misalnya API 29,47 MiB dan logger 20,3 MiB. Perbedaan itu normal. Untuk keputusan "
        "kapasitas, memory.peak lebih konservatif. Swap VM nol berarti tidak ada halaman anonim yang "
        "dipindahkan ke disk, sehingga tekanan memori akan langsung terasa sebagai reclaim page cache "
        "atau OOM. Pada pengujian ini tidak ada OOM."))
    dk.par(d, (
        "Pemulihan bergantung pada konsistensi salinan, bukan pada kecepatan menyalin berkas. SQLite "
        "backup API membaca snapshot saat basis data tetap melayani penulisan. Salinan kemudian "
        "di-checkpoint dan dihitung SHA-256. Ketiga trial menghasilkan jumlah baris dan SHA yang cocok, "
        "sehingga salinan dapat dipakai untuk restore. RTO 18,255 detik terdiri dari waktu copy/restore "
        "sekitar 7,17 detik dan waktu startup serta verifikasi. RPO 43,047 detik berasal dari data yang "
        "masuk setelah backup, yaitu 242–252 baris. RPO ini tidak otomatis berlaku untuk produksi karena "
        "interval backup belum dijadwalkan. Yang dibuktikan adalah prosedur dan alat ukurnya, bukan "
        "jaminan kehilangan data maksimal satu jam."))
    dk.par(d, (
        "Hardening berhasil menutup lima temuan penuh, yaitu akses MQTT anonim, dashboard tanpa login, "
        "container root, firewall, dan SSH. Dua temuan baru sebagian. Dashboard masih HTTP sehingga "
        "kredensial basic auth dapat terlihat di jaringan yang tidak terenkripsi. F-08 belum ditutup "
        "karena header versi dan security header belum diatur. F-09 belum memiliki rate limit atau IDS. "
        "F-06 tidak dapat diselesaikan di dalam VM SeaBIOS karena Secure Boot membutuhkan firmware dan "
        "rantai boot di luar kendali tamu. Pembagian status ini penting agar hardening tidak dilaporkan "
        "sebagai satu status biner yang menyesatkan."))
    dk.par(d, (
        "Bila dihubungkan dengan kepingan #8–#13, hasil ini menunjukkan bahwa batas sumber daya tidak "
        "bekerja sendiri. I-5 dan I-6 menjelaskan mengapa VM tanpa swap dengan puncak 150,96 dari "
        "384 MiB masih menyisakan ruang, tetapi belum menjamin keamanan memori pada beban lain. K-4 "
        "menjelaskan penurunan tulis disk 22,60 → 2,63 GiB/jam melalui WAL, batch, dan rotasi log. "
        "K-5 menjelaskan pembagian 2 vCPU dan 972 MiB ke lima container dengan batas 1,50 inti serta "
        "384 MiB. I-7 menjelaskan hasil 5 tuntas, 2 sebagian, 1 belum, dan 1 tidak dapat dimitigasi. "
        "K-6 menjelaskan mengapa simulator 50 node tidak mewakili firmware Zephyr atau FreeRTOS. "
        "Gateway ini adalah gabungan dari kelima konsep tersebut, bukan hanya kumpulan container "
        "yang menyala."))

    dk.h2(d, "5.2 Kajian Tren Sistem Operasi dan Posisi Proyek")
    dk.par(d, (
        "Tren yang dipilih adalah observabilitas eBPF. Pemilihan ini relevan karena gateway memiliki "
        "banyak proses dan menulis ke beberapa media, sementara alat seperti docker stats hanya "
        "menunjukkan agregat container. eBPF dapat memasang probe pada tracepoint kernel dan menghitung "
        "peristiwa per proses tanpa mengubah aplikasi (Gregg, 2019; Linux Kernel Documentation, n.d.-c). "
        "Pada demo lima detik, bpftrace mencatat 52 write dari python, 48 dari mosquitto, 24 dari "
        "containerd, 11 dari dockerd, dan 9 dari containerd-shim. Angka ini cukup untuk menunjukkan "
        "atribusi awal, belum cukup untuk menjelaskan berkas mana yang ditulis."))
    dk.par(d, (
        "Posisi proyek berada di antara RTOS node dan Linux gateway. Node Zephyr atau FreeRTOS tidak "
        "memiliki eBPF dan tidak membutuhkan alat itu. Gateway Linux memiliki kernel, filesystem, dan "
        "container yang cocok untuk observabilitas eBPF, tetapi sumber dayanya terbatas. bpftrace "
        "memakai memori dan CPU untuk memuat program serta menyimpan map. Karena itu demo ini bersifat "
        "opsional dan tidak dijalankan selama uji kinerja utama. Untuk produksi, probe perlu dibatasi "
        "pada peristiwa yang penting, misalnya write ke tani.db, fsync, OOM, atau latency MQTT, dengan "
        "anggaran overhead yang diukur."))
    dk.par(d, (
        "Tren lain yang muncul pada 2025–2026 adalah penggunaan Rust untuk komponen sistem yang "
        "memerlukan keamanan memori dan RTOS modular untuk perangkat berdaya rendah. Proyek ini tidak "
        "mengklaim sudah memakai keduanya. Bahasa utama gateway tetap Python karena kesesuaian dengan "
        "starter kit dan kemudahan pembacaan. Pemilihan eBPF memberi nilai tambah berupa bukti "
        "observabilitas yang dapat diperiksa, tanpa menambah dependensi baru ke jalur data utama."))
    dk.par(d, (
        "Posisi proyek terhadap tren tersebut adalah sebagai prototipe edukasi dan evaluasi, bukan "
        "produk. Kekuatannya ada pada pengukuran yang dapat diulang, pemisahan layanan, dan bukti "
        "hardening. Kekurangan yang tersisa adalah cakupan satu VM, data simulator, dan belum adanya "
        "monitoring jangka panjang. UAS dapat memperluas salah satu sisi, misalnya uji 100–250 node, "
        "simulasi kehilangan daya, atau probe eBPF yang lebih spesifik."))

    dk.h2(d, "5.3 Keterbatasan")
    dk.par(d, (
        "Keterbatasan berikut memengaruhi seberapa jauh hasil dapat digeneralisasi. Saya memisahkannya "
        "dari kesimpulan agar pembaca dapat menilai klaim yang dibuat."))
    nomor_butir(d, 1, (
        "Baseline dan optimasi berbeda pada beberapa variabel sekaligus, yaitu TLS, autentikasi, ACL, "
        "WAL, batch, buffer, batas log, dan hardening. Selisih kinerja tidak dapat diatribusikan ke "
        "satu perubahan."))
    nomor_butir(d, 2, (
        "Pengujian hanya satu VM dengan 2 vCPU, 972 MiB RAM, swap 0, dan disk qcow2. Hasil tidak "
        "mewakili server besar, jaringan seluler, atau kartu SD yang aus."))
    nomor_butir(d, 3, (
        "Durasi 60 detik dan tiga ulangan cukup untuk membandingkan kondisi, tetapi tidak menangkap "
        "pola harian, checkpoint jangka panjang, atau kebocoran memori lambat."))
    nomor_butir(d, 4, (
        "Urutan baseline lalu optimasi tidak diacak. Cache, suhu host, dan proses lain dapat berubah "
        "antara kedua kondisi. Efek warm-up tidak diisolasi."))
    nomor_butir(d, 5, (
        "Sensor adalah simulator Python. Konsumsi CPU dan RAM simulator tidak mewakili firmware Zephyr "
        "atau FreeRTOS pada papan nyata."))
    nomor_butir(d, 6, (
        "QoS 1 bersifat at-least-once. Logger belum melakukan deduplikasi berdasarkan ID pesan, sehingga "
        "duplikat dapat muncul pada retransmisi. Pengujian tidak mengukur duplikasi secara terpisah."))
    nomor_butir(d, 7, (
        "Tulis disk diukur dari /proc/diskstats seluruh /dev/vda1. Angka mencakup Docker, log, basis "
        "data, dan proses lain. Snapshot log hanya satu titik waktu setelah optimasi."))
    nomor_butir(d, 8, (
        "Uji pemulihan merusak 4096 byte pertama tani.db dan menghapus -wal/-shm. Skenario ini tidak "
        "mencakup kehilangan seluruh volume, kerusakan disk fisik, atau mati daya saat checkpoint."))
    nomor_butir(d, 9, (
        "RPO 43 detik adalah hasil percobaan dengan jeda 30 detik, bukan jaminan backup terjadwal. "
        "RTO dapat berubah pada basis data yang lebih besar atau salinan jaringan."))
    nomor_butir(d, 10, (
        "Hardening belum selesai. Dashboard masih HTTP, F-08 belum ditutup, F-09 belum memiliki rate "
        "limit atau IDS, dan F-06 tidak dapat dimitigasi di VM SeaBIOS. Private key broker masih 0644 "
        "di host karena bind mount, sehingga deployment nyata perlu secret dengan permission yang benar."))
    nomor_butir(d, 11, (
        "Gambar bukti adalah render PIL dari transkrip, bukan tangkapan layar desktop. Gambar 4.4 adalah "
        "potongan transkrip. eBPF hanya demo lima detik tanpa pengukuran overhead."))
    nomor_butir(d, 12, (
        "Video presentasi TBP-2 sudah diunggah ke YouTube pada 19 Desember 2026 "
        "(https://youtu.be/1dimblinOpc), sedangkan video final UAS masih difinalkan. Artikel dan "
        "monograf sudah selesai dirakit, tetapi repositori daring, notulen final, dan lembar "
        "kontribusi bertanda tangan belum ada. Dokumen ini tidak mengklaim hal-hal tersebut sudah "
        "selesai."))


def bab6(d):
    dk.h1(d, "Bab 6 Penutup", halaman_baru=True)
    dk.h2(d, "6.1 Kesimpulan")
    nomor_butir(d, 1, (
        "Gateway-tani berhasil menjalankan lima layanan pada beban 50 node dengan throughput 49,74 "
        "pesan/detik dan 0% pesan hilang. Optimasi menurunkan tulis disk 88,4% dan latensi rata-rata "
        "dari 23,7 menjadi 13,3 ms, terutama karena hilangnya ekor 342 ms. Median relatif tetap, "
        "sehingga perbaikan utama ada pada variasi dan biaya tulis, bukan kecepatan request biasa."))
    nomor_butir(d, 2, (
        "Seluruh container berada di bawah batas cgroup v2. Peak tertinggi 53,90 dari 128 MiB pada API, "
        "total 150,96 dari 384 MiB, swap 0, dan oom_kill 0. VM tanpa swap tidak mengalami tekanan yang "
        "memaksa OOM, tetapi kapasitas ini belum diuji untuk beban yang jauh lebih besar."))
    nomor_butir(d, 3, (
        "Prosedur backup dan restore terbukti konsisten pada tiga trial. RTO rata-rata 18,255 detik, "
        "RPO 43,047 detik, jumlah baris dan SHA-256 cocok, API kembali HTTP 200, dan 36 baris baru masuk "
        "setelah restart. Persistensi volume juga terbukti dengan selisih 0 baris setelah compose down "
        "tanpa -v dan compose up."))
    nomor_butir(d, 4, (
        "Lima temuan I-7 tuntas, dua sebagian, satu belum, dan satu tidak dapat dimitigasi di VM. "
        "Klaim keamanan yang jujur adalah peningkatan yang terverifikasi, bukan gateway yang bebas "
        "dari risiko. Dashboard HTTP, information disclosure, dan tidak adanya rate limit atau IDS "
        "masih menjadi pekerjaan lanjutan."))
    nomor_butir(d, 5, (
        "eBPF dapat dipakai untuk atribusi syscall write per proses tanpa mengubah aplikasi. Demo lima "
        "detik menunjukkan python, mosquitto, containerd, dockerd, dan containerd-shim dapat dipisahkan. "
        "Demo ini belum menjadi sistem monitoring dan belum mengukur overhead."))

    dk.h2(d, "6.2 Rekomendasi")
    dk.par(d, (
        "Rekomendasi berikut dibagi menjadi tindakan teknis, tindakan organisasi, dan lanjutan UAS. "
        "Prioritas pertama adalah hal yang masih membuka risiko, bukan penambahan fitur."))
    nomor_butir(d, 1, (
        "Aktifkan HTTPS pada dashboard, misalnya dengan reverse proxy TLS dan sertifikat lokal. "
        "Setelah itu, uji ulang F-02 dan pastikan basic auth tidak dikirim melalui HTTP."))
    nomor_butir(d, 2, (
        "Tutup F-08 dengan menonaktifkan server_tokens, menambahkan header keamanan, dan membatasi "
        "endpoint riwayat. Tambahkan rate limit serta log terpusat untuk F-09."))
    nomor_butir(d, 3, (
        "Jadwalkan backup berkala di luar VM, uji restore secara berkala, dan simpan salinan pada media "
        "atau host yang berbeda. RPO produksi harus ditetapkan dari kebutuhan, bukan dari hasil satu "
        "percobaan 43 detik."))
    nomor_butir(d, 4, (
        "Ganti kredensial demo, pindahkan private key ke secret dengan permission 0600 atau mekanisme "
        "Docker secret yang sesuai, dan jangan menyimpan kunci produksi di repositori. Perbaiki "
        "kepemilikan berkas volume agar backup hanya dapat dibaca user yang berwenang."))
    nomor_butir(d, 5, (
        "Uji beban 100–250 node, latensi jaringan, kehilangan daya, dan duplikasi QoS 1. Tambahkan "
        "deduplikasi berbasis ID pesan sebelum gateway dipakai untuk data yang harus tepat sekali."))
    nomor_butir(d, 6, (
        "Untuk UAS, perluas eBPF menjadi probe write per berkas atau fsync, lalu bandingkan dengan "
        "/proc/diskstats. Video presentasi TBP-2 10:58,3 sudah diunggah ke YouTube pada 19 Desember "
        "2026 (https://youtu.be/1dimblinOpc); video final UAS 7–10 menit, repositori daring, notulen "
        "final, dan lembar kontribusi bertanda tangan masih menunggu. Artikel dan monograf sudah "
        "selesai dirakit, sehingga pekerjaan yang tersisa adalah pemutakhiran tautan dan pengesahan "
        "administrasi."))
    nomor_butir(d, 7, (
        "Untuk kampus atau UMKM, gateway ini layak dipakai sebagai alat belajar dan prototipe, bukan "
        "langsung sebagai perangkat produksi. Pendampingan dan audit ulang diperlukan sebelum dipasang "
        "di lahan."))

    dk.h2(d, "6.3 Status Luaran dan Tindak Lanjut")
    dk.par(d, (
        "Tabel 6.1 mencatat status pada 20 Desember 2026. Status “selesai” berarti bukti sudah ada di "
        "folder proyek. Status “sebagian” atau “belum” tidak boleh diubah menjadi klaim selesai hanya "
        "karena dokumen sudah dirakit."))
    ket_tabel(d, "Tabel 6.1 Status luaran UAS dan pekerjaan lanjutan.")
    dk.tabel(d,
        ["Luaran", "Status", "Bukti atau catatan"],
        [
            ["Prototipe lima container", "Selesai", "VM uas-gateway, 5/5 Up, 3 healthy"],
            ["Uji kinerja baseline vs optimasi", "Selesai", "3 ulangan tiap kondisi, Tabel 4.2"],
            ["Uji memori dan swap", "Selesai", "cgroup v2, Tabel 4.3, OOM 0"],
            ["Uji pemulihan RTO/RPO", "Selesai", "3 trial, Tabel 4.5, SHA cocok"],
            ["Uji persistensi", "Selesai", "Tabel 4.6, selisih 0 baris"],
            ["Hardening I-7", "Sebagian", "5 tuntas, 2 sebagian, 1 belum, 1 tidak dapat"],
            ["Kajian tren dan demo eBPF", "Selesai (demo)", "Tabel 4.8, 5 detik bpftrace"],
            ["Monograf UAS Bab 1–6", "Selesai", "Dokumen ini; 25–40 halaman"],
            ["Artikel ilmiah UAS", "Selesai", "10 hlm, 21 rujukan, 7 tabel, 2 gambar"],
            ["Salindia dan naskah video", "Selesai", "12 slide (PDF); dokumen/naskah-video-tbp2.md"],
            ["Video presentasi TBP-2", "Selesai (10:58,3)", "10:58,3; 42.811.762 B; 78 audio (45 asli + 33 klon), 0 TTS; YouTube 19 Des 2026: https://youtu.be/1dimblinOpc"],
            ["Video final UAS (7–10 menit)", "Dalam finalisasi", catatan_video_uas()],
            ["Repositori daring", "Belum", "Folder lokal; belum ada remote git"],
            ["Notulen rapat final", "Draf", "Tanggal, kehadiran, dan paraf belum dikonfirmasi"],
            ["Lembar kontribusi", "Draf", catatan_kontribusi()],
        ],
        lebar=[4.4, 3.0, 9.0], ukuran=7.5)


def daftar_pustaka(d):
    dk.h1(d, "Daftar Pustaka", halaman_baru=True)
    for teks in [
        "Docker Inc. (n.d.). Docker Docs — Compose file reference: deploy.resources dan volumes. https://docs.docker.com/reference/compose-file/deploy/",
        "Eclipse Mosquitto. (n.d.). mosquitto.conf(5) manual page. https://mosquitto.org/man/mosquitto-conf-5.html",
        "FreeRTOS. (n.d.). FreeRTOS Kernel Book and Documentation. https://www.freertos.org/Documentation/02-Kernel/00-Index",
        "Gregg, B. (2019). BPF Performance Tools: Linux System and Application Observability. Addison-Wesley.",
        "Helmiawan, M. A. (2026). Proyek dan UAS Sistem Operasi - C: Tugas Berbasis Proyek dan Ujian Akhir Semester. Program Studi Informatika, Universitas Sebelas April.",
        "I-5. (2026). Translasi Alamat dan Manajemen Memori (Laporan TI-5, Kepingan #8). Program Studi Informatika, Universitas Sebelas April.",
        "I-6. (2026). Simulasi Page Replacement dan Analisis Virtual Memory (Laporan TI-6, Kepingan #9). Program Studi Informatika, Universitas Sebelas April.",
        "I-7. (2026). Audit Keamanan Gateway IoT: Daftar Periksa, Temuan Risiko, dan Rekomendasi Mitigasi pada VM Gateway Kebun (Laporan TI-7, Kepingan #12). Program Studi Informatika, Universitas Sebelas April.",
        "K-4 Kelompok 1. (2026). Perancangan Sistem Berkas dan Penyimpanan untuk Pencatatan Log Sensor pada Kartu SD (Laporan TK-4C, Kepingan #10). Program Studi Informatika, Universitas Sebelas April.",
        "K-5 Kelompok 1. (2026). Implementasi dan Perbandingan VM dan Container (Laporan TK-5C, Kepingan #11). Program Studi Informatika, Universitas Sebelas April.",
        "K-6 Kelompok 1. (2026). Kajian SO Mobile dan Embedded (Laporan TK-6C, Kepingan #13). Program Studi Informatika, Universitas Sebelas April.",
        "Linux Kernel Documentation. (n.d.-a). Control Group v2. https://docs.kernel.org/admin-guide/cgroup-v2.html",
        "Linux Kernel Documentation. (n.d.-b). ext4 General Information. https://docs.kernel.org/filesystems/ext4/general.html",
        "Linux Kernel Documentation. (n.d.-c). BPF Documentation. https://docs.kernel.org/bpf/",
        "nginx. (n.d.). Module ngx_http_auth_basic_module. https://nginx.org/en/docs/http/ngx_http_auth_basic_module.html",
        "OASIS. (2019). MQTT Version 5.0 (OASIS Standard). https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html",
        "Silberschatz, A., Galvin, P. B., & Gagne, G. (2018). Operating System Concepts (10th ed.). Wiley.",
        "SQLite. (n.d.-a). Write-Ahead Logging. https://www.sqlite.org/wal.html",
        "SQLite. (n.d.-b). Backup API. https://www.sqlite.org/backup.html",
        "Tanenbaum, A. S., & Bos, H. (2023). Modern Operating Systems (5th ed.). Pearson.",
        "Zephyr Project. (n.d.). Kernel Services. https://docs.zephyrproject.org/latest/kernel/services/index.html",
    ]:
        pustaka(d, teks)

def lampiran(d):
    dk.h1(d, "Lampiran 1 Pernyataan Penggunaan AI Generatif", halaman_baru=True)
    dk.par(d, (
        "Kami memakai alat bantu AI generatif GPT-6.3 Astra (OpenAI) untuk memahami konsep, menyusun "
        "kerangka, merapikan bahasa, tabel, dan diagram, membuat gambar serta salindia, menyusun naskah "
        "video, dan membuat skrip pembangun dokumen (laporan, artikel, dan monograf). Bantuan tersebut "
        "tidak menggantikan pelaksanaan perintah di VM: semua perintah dijalankan pada VM uas-gateway, "
        "dan setiap angka pada monograf ini dicocokkan dengan berkas transkrip di bukti-tbp2/ serta "
        "dihitung ulang oleh skrip pembangun. Kami bertanggung jawab atas isi dokumen dan akan "
        "mempertanggungjawabkannya pada presentasi."))
    ket_tabel(d, "Tabel L.1 Penggunaan AI generatif, bagian yang dibantu, dan verifikasinya.")
    dk.tabel(d,
        ["Alat/model", "Tujuan", "Bagian yang dibantu", "Verifikasi"],
        [
            ["GPT-6.3 Astra (OpenAI)",
             "Memahami konsep, menyusun kerangka, merapikan bahasa, tabel, diagram, gambar, salindia, "
             "naskah video, dan skrip pembangun dokumen",
             "Bab 1–6, lampiran, gambar, salindia, naskah video, artikel IMRaD, dan monograf ini",
             "Angka dibaca ulang dari ringkasan-kinerja.json dan transkrip bukti-tbp2/ dengan "
             "assertion, perintah dijalankan di VM, PDF diperiksa halaman per halaman"],
        ],
        lebar=[3.2, 5.2, 4.0, 4.0], ukuran=7.8)
    dk.par(d, (
        f"Pernyataan ini disusun untuk Monograf UAS Kelompok 1 dengan tanggal perakitan "
        f"{TANGGAL_UAS}. Nama dan NIM anggota tercantum lengkap; tanda tangan diisi saat pengesahan. "
        "Dokumen ini belum ditandatangani secara basah, dan tidak ada tanda tangan yang dipalsukan."))
    for peran, nama, nim in NAMA:
        p = d.add_paragraph(style="Normal")
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(f"{nama} ({nim}) — {peran}")
        r.font.size = Pt(10)
    p = d.add_paragraph(style="Normal")
    r = p.add_run(f"Tanggal: {TANGGAL_UAS} (tanggal perakitan dokumen). "
                  "Tanda tangan: ____________________ (diisi saat pengesahan; belum ditandatangani).")
    r.font.size = Pt(10)

    dk.h1(d, "Lampiran 2 Log Kerja Kelompok", halaman_baru=True)
    dk.par(d, (
        "Log ini disusun dari timestamp transkrip dan waktu berkas. Log ini mencatat pekerjaan teknis, "
        "bukan daftar hadir rapat. Kehadiran, tempat, dan paraf anggota berada pada notulen rapat yang "
        "masih berstatus draf dan belum dikonfirmasi."))
    ket_tabel(d, "Tabel L.2 Log kerja teknis TBP-2 (18 Desember 2026) dan finalisasi UAS (19–20 Desember 2026, WIB).")
    dk.tabel(d,
        ["Waktu", "Kegiatan", "Keluaran", "Bukti"],
        [
            ["05:30–05:31", "Pemeriksaan integrasi TBP-1: lima container, aliran 12 node, volume, cgroup",
             "5/5 Up, 3 healthy, +180 baris/30 detik", "bukti/00–09"],
            ["06:24", "Audit keamanan sebelum hardening", "Temuan F-01 sampai F-09 tercatat", "keamanan-sebelum.txt"],
            ["06:36–06:40", "Uji beban baseline 50 node, tiga ulangan", "Throughput 49,34 pesan/detik, 0% hilang", "kinerja-baseline-1..3.txt"],
            ["06:45", "Hardening host, container, MQTT, dashboard, dan SSH", "UFW aktif, TLS 8883, auth dashboard, user non-root", "hardening-vm.txt"],
            ["06:45", "Audit keamanan sesudah hardening", "5 tuntas, 2 sebagian, 1 belum, 1 tidak dapat", "keamanan-sesudah.txt"],
            ["06:46–06:50", "Uji beban optimasi 50 node, tiga ulangan", "Throughput 49,74 pesan/detik, tulis disk −88,4%", "kinerja-optimasi-1..3.txt"],
            ["06:52", "Pengukuran memori, swap, cgroup, dan disk", "Peak total 150,96/384 MiB, swap 0, OOM 0", "memori-vm.txt"],
            ["06:53", "Pengukuran log dan konfigurasi rotasi", "json-file 1m×1, api.log 48.229 byte", "log-disk.txt"],
            ["06:57–07:00", "Tiga trial backup, kerusakan, restore, verifikasi", "RTO 18,255 s, RPO 43,047 s, SHA cocok", "pemulihan-1..3.txt"],
            ["07:02", "Uji persistensi compose down tanpa -v dan up", "55.593 baris tetap, 4 volume, auth 401/200", "persistensi.txt"],
            ["07:04", "Demo eBPF lima detik", "Write per proses: python 52, mosquitto 48", "ebpf-tren.txt"],
            ["07:09–07:12", "Pembuatan gambar dan laporan TBP-2", "Laporan 36 halaman, DOCX dan PDF", "dokumen/"],
            ["07:12–07:43", "Pembuatan salindia dan naskah video", "12 slide, pratinjau PDF, naskah video", "TBP-2_Presentasi_Kelompok1.pptx, naskah-video-tbp2.md"],
            ["07:51–08:03", "Unggah TBP-2 ke Google Drive dan verifikasi", "30 berkas saat itu (arsip awal), rclone check 0 beda", "gdrive:Tugas/SO/UAS/TBP-2-Gateway-Tani"],
            ["19 Des 23.54–23.58", "Rekam ulang Demo A/B/C terminal full-frame", "Tiga klip demo asli tanpa header, footer, label, overlay", "TBP-2_Video_Final_Kelompok1.mp4"],
            ["19–20 Des", "Penggantian audio video ke suara anggota", "78 bagian: 45 rekaman asli + 33 klon; 0 edge-tts", "dokumen/suara/"],
            ["20 Des", "Subtitle, artikel IMRaD, dan monograf UAS", "SRT 78 cue; artikel 10 hlm; monograf ini", "dokumen/"],
        ],
        lebar=[2.2, 6.0, 5.2, 3.0], ukuran=7.6)

    dk.h1(d, "Lampiran 3 Lembar Kontribusi dan Penilaian Sejawat", halaman_baru=True)
    folder, berkas = berkas_kontribusi()
    dk.par(d, (
        "Persentase kontribusi berikut adalah usulan leader kelompok, bukan skor penilaian sejawat. "
        "Nilai ini belum final karena setiap anggota belum mengisi skor 1–5 dan belum menandatangani. "
        "Tabel ini disediakan agar pembagian kerja dapat diperiksa, bukan untuk menggantikan lembar "
        "penilaian yang diwajibkan template."))
    if folder:
        dk.par(d, (
            f"Lembar kontribusi per anggota disiapkan terpisah di {folder.relative_to(ROOT)}/ "
            f"({len(berkas)} berkas: {', '.join(berkas)}). Monograf ini tidak mengisi skor atau tanda "
            "tangan atas nama anggota."))
    else:
        dk.par(d, (
            "Lembar kontribusi per anggota disiapkan terpisah di lembar-kontribusi/ (tiga berkas, satu "
            "per anggota). Pada saat monograf ini dirakit, folder tersebut belum tersedia, sehingga "
            "monograf ini tidak memuat skor atau tanda tangan anggota."))
    ket_tabel(d, "Tabel L.3 Usulan pembagian kontribusi Kelompok 1 (bukan penilaian sejawat).")
    dk.tabel(d,
        ["Kode", "Nama", "Peran", "Kontribusi utama", "Usulan", "Status"],
        [
            ["R1", "Dendy Zainal Mutaqien", "Arsitek & Integrator",
             "Integrasi, pengujian, dokumentasi, koordinasi", "60%", "Usulan"],
            ["R2", "R. Sangga Buana", "Penyimpanan & Pemulihan; Kinerja & Memori",
             "Basis data, backup/restore, pengukuran memori dan kinerja", "20%", "Usulan"],
            ["R3", "M. Azkal Azkiya", "Keamanan",
             "Audit I-7, hardening, verifikasi akses", "20%", "Usulan"],
            ["", "Total", "", "", "100%", ""],
        ],
        lebar=[1.2, 3.6, 4.0, 5.0, 1.4, 1.4], ukuran=7.8)
    dk.par(d, (
        "Skor penilaian sejawat 1–5, catatan kehadiran, dan tanda tangan belum diisi dan tidak "
        "dikarang. Lembar per anggota diisi masing-masing sesuai Lampiran B dan dikumpulkan bersama "
        "luaran UAS."))

    dk.h1(d, "Lampiran 4 Indeks Bukti, Perintah Reproduksi, dan Daftar Periksa", halaman_baru=True)
    dk.par(d, (
        "Seluruh berkas bukti berada di proyek-uas/bukti-tbp2/. Angka pada laporan dibaca dari berkas "
        "tersebut, bukan diketik ulang dari ingatan. Tabel L.4 memetakan berkas ke isi dan subbab yang "
        "memakainya."))
    ket_tabel(d, "Tabel L.4 Indeks berkas bukti TBP-2.")
    dk.tabel(d,
        ["Berkas", "Isi", "Angka kunci", "Subbab"],
        [
            ["kinerja-baseline-1..3.txt", "Tiga ulangan beban 50 node baseline",
             "49,34 pesan/detik, 0% hilang, 22,60 GiB/jam", "4.2"],
            ["kinerja-optimasi-1..3.txt", "Tiga ulangan beban 50 node optimasi",
             "49,74 pesan/detik, 0% hilang, 2,63 GiB/jam", "4.2"],
            ["ringkasan-kinerja.json", "Agregat rata-rata dan data per ulangan",
             "Dipakai untuk Tabel 4.2 dan Gambar 4.1", "4.2"],
            ["memori-vm.txt", "free -m, swap, cgroup, memory.peak, OOM",
             "Peak total 150,96/384 MiB, swap 0", "4.2"],
            ["log-disk.txt", "Ukuran log, rotasi, mode SQLite, docker stats",
             "Broker 157.328 B, api.log 48.229 B, WAL", "4.2"],
            ["pemulihan-1..3.txt", "Backup, kerusakan, restore, RTO/RPO, SHA",
             "RTO 18,255 s, RPO 43,047 s, 36 baris baru", "4.3"],
            ["persistensi.txt", "compose down tanpa -v, up, hitung baris, auth",
             "55.593 → 55.593, selisih 0", "4.3"],
            ["keamanan-sebelum.txt", "Audit I-7 sebelum hardening", "9 temuan, akses anonim berhasil", "4.4"],
            ["hardening-vm.txt", "Perubahan UFW, SSH, Docker, dan hak akses", "UFW aktif, user keluar grup docker", "4.4"],
            ["keamanan-sesudah.txt", "Audit I-7 sesudah hardening", "5 tuntas, 2 sebagian, 1 belum", "4.4"],
            ["ebpf-tren.txt", "bpftrace sys_enter_write lima detik", "python 52, mosquitto 48, total 144", "4.5"],
            ["bukti-tbp2/*.png", "Gambar arsitektur, grafik, dan render transkrip", "Gambar 3.1 dan 4.1–4.5", "3.1, 4.2–4.5"],
        ],
        lebar=[3.8, 5.6, 4.8, 2.0], ukuran=7.4)
    dk.par(d, (
        "Perintah berikut dipakai untuk mereproduksi bukti pada salinan VM. Jangan menjalankannya pada "
        "folder bukti final karena skrip akan menimpa berkas dengan nama yang sama."))
    kode_jaga(d, (
        "cd /opt/proyek\n"
        "sudo bash scripts/uji_kinerja.sh optimasi 1 50 60 1 tls\n"
        "sudo bash scripts/ukur_memori.sh\n"
        "sudo bash scripts/ukur_log.sh\n"
        "sudo bash scripts/uji_pemulihan.sh 1 30\n"
        "sudo bash scripts/uji_persistensi.sh\n"
        "sudo bash scripts/demo_ebpf.sh"), ukuran=7.4)
    dk.par(d, (
        "Baseline memerlukan konfigurasi TBP-1, yaitu broker 1883 anonim tanpa TLS. Perintah "
        "uji_kinerja.sh baseline 1 50 60 1 plain hanya mengganti port klien. Broker harus benar-benar "
        "dikembalikan ke konfigurasi baseline sebelum perintah itu dijalankan. Jangan membuka 1883 pada "
        "stack hardened yang sedang dipakai."))
    p_ket = ket_tabel(d, "Tabel L.5 Daftar periksa pengumpulan UAS.")
    p_ket.paragraph_format.page_break_before = True
    dk.tabel(d,
        ["Butir", "Status", "Catatan"],
        [
            ["Dokumen TBP-1", "Selesai", "DOCX dan PDF 10 halaman"],
            ["Prototipe terintegrasi", "Selesai", "5 container, 3 healthy"],
            ["Uji kinerja dan memori", "Selesai", "3 ulangan, cgroup v2"],
            ["Uji pemulihan dan hardening", "Selesai dengan catatan", "5 tuntas, 2 sebagian, 1 belum, 1 tidak dapat"],
            ["Monograf UAS Bab 1–6", "Selesai", "dokumen/Monograf_UAS_Kelompok1.docx dan .pdf, 25–40 hlm, termasuk daftar pustaka dan lampiran"],
            ["Salindia presentasi", "Selesai", "10–12 slide, PDF preview"],
            ["Naskah video", "Selesai", "Segmen dan cue untuk semua anggota"],
            ["Unggahan Google Drive", "Sebagian", "Arsip terakhir 19 Des 2026 di Folder UAS/TBP-2-Gateway-Tani (30 berkas saat itu, rclone check 0 beda); build final 10:58,3 + demo full-frame + laporan terbaru belum diunggah ulang"],
            ["Unggahan LMS", "Belum", "Belum diunggah; menunggu berkas final kelompok"],
            ["Video presentasi TBP-2 (YouTube)", "Selesai", "Diunggah 19 Desember 2026; 10:58,3; 42.811.762 B; https://youtu.be/1dimblinOpc"],
            ["Video final UAS", "Dalam finalisasi", catatan_video_uas()],
            ["Repositori daring", "Belum", "Folder lokal proyek-uas/; belum ada remote git atau URL publik"],
            ["Notulen dan kontribusi", "Draf siap tanda tangan", "Notulen R1 menunggu konfirmasi; lembar per anggota di lembar-kontribusi/ (lihat Subbab 1.6 dan Lampiran 3)"],
            ["Monograf UAS", "Selesai", "dokumen/Monograf_UAS_Kelompok1.docx dan .pdf, 25–40 hlm"],
            ["Artikel UAS", "Selesai", "dokumen/Artikel_Ilmiah_UAS_Kelompok1.pdf, 10 hlm, IMRaD, 21 rujukan"],
        ],
        lebar=[5.0, 3.2, 8.0], ukuran=7.8)


def rapikan_jarak(d):
    """Rapatkan jarak tanpa mengubah ukuran font dan heading template."""
    st = d.styles
    st["Heading 1"].paragraph_format.space_before = Pt(11)
    st["Heading 2"].paragraph_format.space_before = Pt(5.5)
    st["Heading 1"].paragraph_format.keep_with_next = True
    st["Heading 2"].paragraph_format.keep_with_next = True
    for p in d.paragraphs:
        sa = p.paragraph_format.space_after
        if p._p.xpath(".//w:drawing"):
            p.paragraph_format.space_before = Pt(3)
        if p.style.name == "Normal" and sa is not None:
            if abs(sa.pt - 6) < 0.01:
                p.paragraph_format.space_after = Pt(3)
            elif abs(sa.pt - 3) < 0.01:
                p.paragraph_format.space_after = Pt(2)
            elif abs(sa.pt - 10) < 0.01:
                p.paragraph_format.space_after = Pt(4)


def utama():
    d = docx.Document(TEMPLATE)
    siapkan_sampul(d)
    abstrak(d)
    bab1(d)
    bab2(d)
    bab3(d)
    bab4(d)
    bab5(d)
    bab6(d)
    daftar_pustaka(d)
    lampiran(d)
    pasang_kaki_dan_kepala(d)
    rapikan_jarak(d)
    cp = d.core_properties
    cp.title = "Monograf UAS — Rancang Bangun Gateway IoT Smart Farming Berbasis Linux/RTOS"
    cp.subject = "Sistem Operasi (USA-WP2260110) — Kelas C, IoT & Smart Farming"
    cp.author = "Kelompok 1 — Dendy Zainal Mutaqien, R. Sangga Buana, M. Azkal Azkiya"
    cp.last_modified_by = "Kelompok 1"
    cp.keywords = "gateway IoT; smart farming; Docker Compose; cgroup v2; MQTT TLS; SQLite WAL; eBPF"
    cp.comments = "Monograf UAS Kelompok 1, 20 Desember 2026"
    cp.category = "Monograf UAS"
    d.save(OUT)
    print("tersimpan:", OUT)


if __name__ == "__main__":
    utama()
