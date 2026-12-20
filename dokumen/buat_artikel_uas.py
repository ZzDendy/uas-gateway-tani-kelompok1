#!/usr/bin/env python3
"""Merakit artikel ilmiah UAS (format IMRaD) Kelompok 1 — Gateway Tani.

Angka dibaca dan diverifikasi terhadap bukti-tbp2/ (transkrip VM uas-gateway,
18 Desember 2026) dan ringkasan-kinerja.json. Gambar diambil apa adanya dari
dokumen/gambar-tbp2/. Sitasi memakai penomoran IEEE [n] yang diberikan menurut
kemunculan pertama; daftar pustaka dihasilkan dari kamus REFS sehingga sitasi
dalam teks dan entri pustaka selalu satu-satu.

Pemakaian:
    /home/dendy/Documents/Tugas/SO/.venv/bin/python dokumen/buat_artikel_uas.py
    soffice --headless --convert-to pdf --outdir dokumen \
        dokumen/Artikel_Ilmiah_UAS_Kelompok1.docx
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AKAR = Path(__file__).resolve().parent.parent
BUKTI = AKAR / "bukti-tbp2"
GAMBAR = AKAR / "dokumen" / "gambar-tbp2"
KELUARAN = AKAR / "dokumen" / "Artikel_Ilmiah_UAS_Kelompok1.docx"

JUDUL = "Rancang Bangun Gateway IoT Hemat Sumber Daya dan Tahan Gangguan untuk Irigasi Pintar"
PENULIS = "Dendy Zainal Mutaqien, R. Sangga Buana, M. Azkal Azkiya"
AFILIASI = "Program Studi Informatika, Universitas Sebelas April"
NIM = "NIM 250660121068, 250660121021, 250660121107"
KATA_KUNCI = "cgroup v2; Docker Compose; gateway IoT; MQTT TLS; SQLite WAL"
KEPALA = "D. Z. Mutaqien dkk. — Gateway IoT Hemat Sumber Daya untuk Irigasi Pintar"

LEBAR_TEKS = 16.0  # cm (A4 21 cm dikurangi margin 2 x 2,5 cm)
FONT = "Times New Roman"
MINUS = "\u2212"


# ---------------------------------------------------------------- angka bukti

def koma(x, n=2):
    s = f"{x:,.{n}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def tanda(x, n=1):
    """Persentase perubahan dengan tanda + atau minus tipografis."""
    s = koma(abs(x), n)
    return ("+" if x >= 0 else MINUS) + s + "%"


def baca(nama):
    return (BUKTI / nama).read_text(encoding="utf-8")


def ambil_data():
    d = {}
    j = json.loads(baca("ringkasan-kinerja.json"))
    b, o = j["baseline"], j["optimasi"]
    d["b"], d["o"] = b, o

    K = {}
    K["tp_b"] = koma(b["avg_throughput_msg_s"])
    K["tp_o"] = koma(o["avg_throughput_msg_s"])
    K["tp_pct"] = tanda((o["avg_throughput_msg_s"] - b["avg_throughput_msg_s"]) / b["avg_throughput_msg_s"] * 100, 2)
    K["loss_b"] = koma(b["avg_loss_pct"])
    K["loss_o"] = koma(o["avg_loss_pct"])
    K["disk60_b"] = koma(b["avg_disk_mib"])
    K["disk60_o"] = koma(o["avg_disk_mib"])
    K["disk60_pct"] = tanda((o["avg_disk_mib"] - b["avg_disk_mib"]) / b["avg_disk_mib"] * 100, 1)
    K["diskh_b"] = koma(b["avg_disk_mib_jam"] / 1024)
    K["diskh_o"] = koma(o["avg_disk_mib_jam"] / 1024)
    K["diskh_pct"] = tanda((o["avg_disk_mib_jam"] - b["avg_disk_mib_jam"]) / b["avg_disk_mib_jam"] * 100, 1)
    K["lat_b"] = koma(b["avg_lat_mean"] * 1000, 1)
    K["lat_o"] = koma(o["avg_lat_mean"] * 1000, 1)
    K["lat_pct"] = tanda((o["avg_lat_mean"] - b["avg_lat_mean"]) / b["avg_lat_mean"] * 100, 1)
    K["med_b"] = koma(b["avg_lat_median"] * 1000, 1)
    K["med_o"] = koma(o["avg_lat_median"] * 1000, 1)
    K["med_pct"] = tanda((o["avg_lat_median"] - b["avg_lat_median"]) / b["avg_lat_median"] * 100, 1)
    # Latensi maksimum adalah permintaan terlambat paling ekstrem dari semua
    # ulangan (bukan rata-rata maksimum per ulangan).
    maks_b = max(r["lat_max"] for r in b["runs"])
    maks_o = max(r["lat_max"] for r in o["runs"])
    K["maks_b"] = koma(maks_b * 1000, 1)
    K["maks_o"] = koma(maks_o * 1000, 1)
    K["maks_pct"] = tanda((maks_o - maks_b) / maks_b * 100, 1)
    K["maks_o_min"] = koma(min(r["lat_max"] for r in o["runs"]) * 1000, 1)
    K["cpuapi_b"] = koma(b["avg_cpu_tani-api"])
    K["cpuapi_o"] = koma(o["avg_cpu_tani-api"])
    K["cpuapi_pct"] = tanda((o["avg_cpu_tani-api"] - b["avg_cpu_tani-api"]) / b["avg_cpu_tani-api"] * 100, 1)
    K["cpulog_b"] = koma(b["avg_cpu_tani-logger"])
    K["cpulog_o"] = koma(o["avg_cpu_tani-logger"])
    K["cpulog_pct"] = tanda((o["avg_cpu_tani-logger"] - b["avg_cpu_tani-logger"]) / b["avg_cpu_tani-logger"] * 100, 1)
    K["cpusen_b"] = koma(b["avg_cpu_sensor-load"])
    K["cpusen_o"] = koma(o["avg_cpu_sensor-load"])
    # Selisih dihitung dari angka yang ditampilkan (22,60 - 2,63), sama seperti
    # pada laporan TBP-2, agar ilustrasi tidak bergeser karena pembulatan.
    selisih_tampil = float(K["diskh_b"].replace(",", ".")) - float(K["diskh_o"].replace(",", "."))
    K["hemat_gib_jam"] = koma(selisih_tampil, 2)
    K["hemat_gib_hari"] = koma(selisih_tampil * 24, 0)

    assert (K["tp_b"], K["tp_o"], K["tp_pct"]) == ("49,34", "49,74", "+0,81%")
    assert (K["loss_b"], K["loss_o"]) == ("0,00", "0,00")
    assert (K["disk60_b"], K["disk60_o"], K["disk60_pct"]) == ("391,49", "45,08", MINUS + "88,5%")
    assert (K["diskh_b"], K["diskh_o"], K["diskh_pct"]) == ("22,60", "2,63", MINUS + "88,4%")
    assert (K["lat_b"], K["lat_o"], K["lat_pct"]) == ("23,7", "13,3", MINUS + "43,9%")
    assert (K["med_b"], K["med_o"], K["med_pct"]) == ("12,6", "13,1", "+4,5%")
    assert (K["maks_b"], K["maks_o"], K["maks_pct"]) == ("342,3", "18,1", MINUS + "94,7%")
    assert (K["cpuapi_b"], K["cpuapi_o"], K["cpuapi_pct"]) == ("10,04", "5,05", MINUS + "49,7%")
    assert (K["cpulog_b"], K["cpulog_o"], K["cpulog_pct"]) == ("5,26", "1,08", MINUS + "79,4%")
    assert (K["cpusen_b"], K["cpusen_o"]) == ("1,56", "2,14")
    assert (K["hemat_gib_jam"], K["hemat_gib_hari"]) == ("19,97", "479")

    m = baca("memori-vm.txt")
    d["memori"] = {}
    for nama in ("broker", "api", "dashboard", "logger", "sensor"):
        blok = re.search(rf"--- {nama} ---(.*?)(?=\n--- |\n=== SELESAI)", m, re.S).group(1)
        d["memori"][nama] = {
            "max": int(re.search(r"memory\.max:\s*(\d+)", blok).group(1)),
            "peak": int(re.search(r"memory\.peak:\s*(\d+)", blok).group(1)),
            "swap": int(re.search(r"memory\.swap\.current:\s*(\d+)", blok).group(1)),
            "oom": int(re.search(r"oom_kill\s+(\d+)", blok).group(1)),
        }
    assert [d["memori"][k]["peak"] for k in ("broker", "api", "dashboard", "logger", "sensor")] == [
        21098496, 56520704, 15642624, 32972800, 32059392]
    assert [d["memori"][k]["max"] for k in ("broker", "api", "dashboard", "logger", "sensor")] == [
        67108864, 134217728, 67108864, 67108864, 67108864]
    assert all(v["swap"] == 0 and v["oom"] == 0 for v in d["memori"].values())
    d["swap_vm"] = int(re.search(r"^Swap:\s+(\d+)", m, re.M).group(1))
    fm = list(map(int, re.search(r"^Mem:\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)", m, re.M).groups()))
    d["free"] = dict(zip(("total", "used", "free", "shared", "buff", "available"), fm))
    assert d["swap_vm"] == 0
    assert d["free"] == {"total": 972, "used": 485, "free": 103, "shared": 1, "buff": 529, "available": 487}

    MiB = 1048576.0
    mem = {}
    for k in ("broker", "api", "dashboard", "logger", "sensor"):
        v = d["memori"][k]
        mem[k] = (koma(v["max"] / MiB, 0), koma(v["peak"] / MiB), koma(v["peak"] / v["max"] * 100, 1) + "%")
    total_max = sum(d["memori"][k]["max"] for k in d["memori"])
    total_peak = sum(d["memori"][k]["peak"] for k in d["memori"])
    mem["total"] = (koma(total_max / MiB, 0), koma(total_peak / MiB), koma(total_peak / total_max * 100, 1) + "%")
    assert mem["broker"] == ("64", "20,12", "31,4%")
    assert mem["api"] == ("128", "53,90", "42,1%")
    assert mem["dashboard"] == ("64", "14,92", "23,3%")
    assert mem["logger"] == ("64", "31,45", "49,1%")
    assert mem["sensor"] == ("64", "30,57", "47,8%")
    assert mem["total"] == ("384", "150,96", "39,3%")
    d["mem"] = mem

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
    assert [x["baris"] for x in d["pulih"]] == [54933, 55005, 55077]
    assert [x["baru"] for x in d["pulih"]] == [242, 245, 252]
    assert all(x["sha"] == "ya" and x["cocok"] == "ya" and x["http"] == "200" and x["tambah"] == 36 for x in d["pulih"])
    d["rpo_rata"] = sum(x["rpo"] for x in d["pulih"]) / 3
    d["rto_rata"] = sum(x["rto"] for x in d["pulih"]) / 3
    d["copy_rata"] = sum(x["copy"] for x in d["pulih"]) / 3
    assert koma(d["rpo_rata"], 3) == "43,047" and koma(d["rpo_rata"], 1) == "43,0"
    assert koma(d["rto_rata"], 3) == "18,255" and koma(d["rto_rata"], 1) == "18,3"
    assert koma(d["copy_rata"], 3) == "7,172" and koma(d["copy_rata"], 2) == "7,17"

    p = baca("persistensi.txt")
    d["persist"] = {
        "sebelum": int(re.search(r"^baris_sebelum_down=(\d+)", p, re.M).group(1)),
        "sesudah": int(re.search(r"^baris_setelah_up=(\d+) selisih=(-?\d+)", p, re.M).group(1)),
        "selisih": int(re.search(r"^baris_setelah_up=(\d+) selisih=(-?\d+)", p, re.M).group(2)),
        "tanpa_auth": re.search(r"^tanpa_auth=(\d+)", p, re.M).group(1),
        "dengan_auth": re.search(r"^dengan_auth=(\d+)", p, re.M).group(1),
        "journal": re.search(r'"journal_mode":\s*"(\w+)"', p).group(1),
        "synchronous": re.search(r'"synchronous":\s*(\d+)', p).group(1),
        "sensor": re.search(r"^(\d+) node sensor mulai.*tls=True", p, re.M).group(1),
        "buffer": re.search(r'"buffer":\s*(\d+)', p).group(1),
        "volume": len(re.findall(r"^gateway-tani_\S+$", p, re.M)),
    }
    assert d["persist"] == {
        "sebelum": 55593, "sesudah": 55593, "selisih": 0, "tanpa_auth": "401", "dengan_auth": "200",
        "journal": "wal", "synchronous": "1", "sensor": "12", "buffer": "7", "volume": 4,
    }

    e = baca("ebpf-tren.txt")
    d["ebpf"] = {nama: int(n) for nama, n in re.findall(r"^@\[([^\]]+)\]:\s*(\d+)$", e, re.M)}
    d["bpftrace"] = re.search(r"bpftrace v([\d.]+)", e).group(1)
    assert d["bpftrace"] == "0.17.0"
    assert d["ebpf"] == {"containerd-shim": 9, "dockerd": 11, "containerd": 24, "mosquitto": 48, "python": 52}
    d["ebpf_total"] = sum(d["ebpf"].values())
    assert d["ebpf_total"] == 144

    d["K"] = K
    return d


# ---------------------------------------------------------------- pustaka

REFS = {
    "silberschatz": "A. Silberschatz, P. B. Galvin, and G. Gagne, Operating System Concepts, 10th ed. Wiley, 2018.",
    "tanenbaum": "A. S. Tanenbaum and H. Bos, Modern Operating Systems, 5th ed. Pearson, 2023.",
    "lkd-cgroup": "Linux Kernel Documentation, “Control Group v2.” [Online]. Available: https://docs.kernel.org/admin-guide/cgroup-v2.html",
    "lkd-ext4": "Linux Kernel Documentation, “ext4 General Information.” [Online]. Available: https://docs.kernel.org/filesystems/ext4/general.html",
    "lkd-bpf": "Linux Kernel Documentation, “BPF Documentation.” [Online]. Available: https://docs.kernel.org/bpf/",
    "sqlite-wal": "SQLite, “Write-Ahead Logging.” [Online]. Available: https://www.sqlite.org/wal.html",
    "sqlite-backup": "SQLite, “Backup API.” [Online]. Available: https://www.sqlite.org/backup.html",
    "docker": "Docker Inc., “Docker Docs — Compose file reference: deploy.resources dan volumes.” [Online]. Available: https://docs.docker.com/reference/compose-file/deploy/",
    "mosquitto": "Eclipse Mosquitto, “mosquitto.conf(5) manual page.” [Online]. Available: https://mosquitto.org/man/mosquitto-conf-5.html",
    "oasis": "OASIS, “MQTT Version 5.0 (OASIS Standard),” 2019. [Online]. Available: https://docs.oasis-open.org/mqtt/mqtt/v5.0/mqtt-v5.0.html",
    "nginx": "nginx, “Module ngx_http_auth_basic_module.” [Online]. Available: https://nginx.org/en/docs/http/ngx_http_auth_basic_module.html",
    "gregg": "B. Gregg, BPF Performance Tools: Linux System and Application Observability. Addison-Wesley, 2019.",
    "freertos": "FreeRTOS, “FreeRTOS Kernel Book and Documentation.” [Online]. Available: https://www.freertos.org/Documentation/02-Kernel/00-Index",
    "zephyr": "Zephyr Project, “Kernel Services.” [Online]. Available: https://docs.zephyrproject.org/latest/kernel/services/index.html",
    "helmiawan": "M. A. Helmiawan, “Proyek dan UAS Sistem Operasi - C: Tugas Berbasis Proyek dan Ujian Akhir Semester,” Program Studi Informatika, Universitas Sebelas April, 2026.",
    "i5": "I-5, “Translasi Alamat dan Manajemen Memori (Laporan TI-5, Kepingan #8),” Program Studi Informatika, Universitas Sebelas April, 2026.",
    "i6": "I-6, “Simulasi Page Replacement dan Analisis Virtual Memory (Laporan TI-6, Kepingan #9),” Program Studi Informatika, Universitas Sebelas April, 2026.",
    "i7": "I-7, “Audit Keamanan Gateway IoT: Daftar Periksa, Temuan Risiko, dan Rekomendasi Mitigasi pada VM Gateway Kebun (Laporan TI-7, Kepingan #12),” Program Studi Informatika, Universitas Sebelas April, 2026.",
    "k4": "K-4 Kelompok 1, “Perancangan Sistem Berkas dan Penyimpanan untuk Pencatatan Log Sensor pada Kartu SD (Laporan TK-4C, Kepingan #10),” Program Studi Informatika, Universitas Sebelas April, 2026.",
    "k5": "K-5 Kelompok 1, “Implementasi dan Perbandingan VM dan Container (Laporan TK-5C, Kepingan #11),” Program Studi Informatika, Universitas Sebelas April, 2026.",
    "k6": "K-6 Kelompok 1, “Kajian SO Mobile dan Embedded (Laporan TK-6C, Kepingan #13),” Program Studi Informatika, Universitas Sebelas April, 2026.",
}

POLA_SITASI = re.compile(r"\[\[([a-z0-9\-|, ]+)\]\]")


def format_nomor(nomor):
    nomor = sorted(set(nomor))
    bagian = []
    i = 0
    while i < len(nomor):
        j = i
        while j + 1 < len(nomor) and nomor[j + 1] == nomor[j] + 1:
            j += 1
        if j - i >= 2:
            bagian.append(f"[{nomor[i]}]–[{nomor[j]}]")
        else:
            bagian.extend(f"[{n}]" for n in nomor[i:j + 1])
        i = j + 1
    return ", ".join(bagian)


# ---------------------------------------------------------------- perakit

RATA = {"kiri": WD_ALIGN_PARAGRAPH.LEFT, "tengah": WD_ALIGN_PARAGRAPH.CENTER,
        "kanan": WD_ALIGN_PARAGRAPH.RIGHT, "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}


def shd(el, warna):
    pr = el.get_or_add_tcPr() if el.tag == qn("w:tc") else el.get_or_add_pPr()
    s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear")
    s.set(qn("w:color"), "auto")
    s.set(qn("w:fill"), warna)
    pr.append(s)


def batas_bawah(p, warna="7F7F7F", sz=6):
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    b = OxmlElement("w:bottom")
    b.set(qn("w:val"), "single")
    b.set(qn("w:sz"), str(sz))
    b.set(qn("w:space"), "4")
    b.set(qn("w:color"), warna)
    pBdr.append(b)
    pPr.append(pBdr)


def set_rfonts(el, nama=FONT):
    rPr = el.get_or_add_rPr()
    rf = rPr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rPr.insert(0, rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), nama)
    # atribut theme menang atas nama font eksplisit; buang agar heading tidak
    # jatuh ke font tema (Noto Sans)
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]


class Artikel:
    def __init__(self, data):
        self.data = data
        self.d = docx.Document()
        self.nomor_sitasi = {}
        self.n_caption_tabel = 0
        self.n_caption_gambar = 0
        self.siapkan()

    # -- sitasi
    def sitasi(self, teks):
        def ganti(m):
            kunci = [k.strip() for k in re.split(r"[|,]", m.group(1)) if k.strip()]
            nomor = []
            for k in kunci:
                if k not in REFS:
                    raise KeyError(f"kunci sitasi tidak dikenal: {k}")
                if k not in self.nomor_sitasi:
                    self.nomor_sitasi[k] = len(self.nomor_sitasi) + 1
                nomor.append(self.nomor_sitasi[k])
            return format_nomor(nomor)
        return POLA_SITASI.sub(ganti, teks)

    # -- halaman dan gaya
    def siapkan(self):
        d = self.d
        s = d.sections[0]
        s.page_width, s.page_height = Cm(21.0), Cm(29.7)
        s.top_margin = s.bottom_margin = Cm(2.5)
        s.left_margin = s.right_margin = Cm(2.5)
        s.header_distance = s.footer_distance = Cm(1.25)

        st = d.styles["Normal"]
        st.font.name = FONT
        st.font.size = Pt(11)
        set_rfonts(st.element)
        lang = OxmlElement("w:lang")
        lang.set(qn("w:val"), "id-ID")
        st.element.get_or_add_rPr().append(lang)
        pf = st.paragraph_format
        pf.line_spacing = 1.15
        pf.space_before = Pt(0)
        pf.space_after = Pt(2)

        for nama, ukuran, sebelum in (("Heading 1", 12, 10), ("Heading 2", 11, 6)):
            h = d.styles[nama]
            h.font.name = FONT
            h.font.size = Pt(ukuran)
            h.font.bold = True
            h.font.italic = False
            h.font.color.rgb = RGBColor(0, 0, 0)
            set_rfonts(h.element)
            hp = h.paragraph_format
            hp.space_before = Pt(sebelum)
            hp.space_after = Pt(4)
            hp.line_spacing = 1.15
            hp.keep_with_next = True
            hp.alignment = WD_ALIGN_PARAGRAPH.LEFT

        # kepala halaman (running head)
        hp = s.header.paragraphs[0]
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r = hp.add_run(KEPALA)
        r.font.size = Pt(8)
        r.italic = True
        r.font.color.rgb = RGBColor(0x59, 0x59, 0x59)
        batas_bawah(hp, "BFBFBF", 4)

        # nomor halaman
        fp = s.footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = fp.add_run()
        for kind in ("begin", "instr", "end"):
            if kind == "instr":
                it = OxmlElement("w:instrText")
                it.set(qn("xml:space"), "preserve")
                it.text = " PAGE "
                run._r.append(it)
            else:
                fc = OxmlElement("w:fldChar")
                fc.set(qn("w:fldCharType"), kind)
                run._r.append(fc)
        run.font.size = Pt(10)

        cp = d.core_properties
        cp.title = JUDUL
        cp.author = "Kelompok 1 — " + PENULIS
        cp.subject = "Artikel ilmiah UAS Sistem Operasi (USA-WP2260110) Kelas C — Informatika Universitas Sebelas April"
        cp.keywords = KATA_KUNCI.replace("; ", "; ")
        cp.language = "id-ID"
        cp.category = "Artikel ilmiah"
        cp.comments = "Data pengujian 18 Desember 2026; angka diverifikasi terhadap bukti-tbp2/."

    # -- blok teks
    def judul(self, teks):
        p = self.d.add_paragraph(style="Normal")
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.line_spacing = 1.1
        r = p.add_run(teks)
        r.bold = True
        r.font.size = Pt(16)
        return p

    def baris_tengah(self, teks, ukuran, tebal=False, miring=False, sesudah=1, sebelum=0):
        p = self.d.add_paragraph(style="Normal")
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(sebelum)
        p.paragraph_format.space_after = Pt(sesudah)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(teks)
        r.font.size = Pt(ukuran)
        r.bold = tebal
        r.italic = miring
        return p

    def h1(self, teks):
        p = self.d.add_paragraph(style="Heading 1")
        r = p.add_run(self.sitasi(teks))
        r.bold = True
        r.font.size = Pt(12)
        r.font.color.rgb = RGBColor(0, 0, 0)
        return p

    def h2(self, teks):
        p = self.d.add_paragraph(style="Heading 2")
        r = p.add_run(self.sitasi(teks))
        r.bold = True
        r.font.size = Pt(11)
        r.font.color.rgb = RGBColor(0, 0, 0)
        return p

    def par(self, teks, indentasi=True, ukuran=None, sesudah=2):
        p = self.d.add_paragraph(style="Normal")
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        if indentasi:
            p.paragraph_format.first_line_indent = Cm(0.75)
        p.paragraph_format.space_after = Pt(sesudah)
        r = p.add_run(self.sitasi(teks))
        if ukuran:
            r.font.size = Pt(ukuran)
        return p

    def butir(self, no, teks):
        p = self.d.add_paragraph(style="Normal")
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(0.9)
        p.paragraph_format.first_line_indent = Cm(-0.55)
        p.paragraph_format.space_after = Pt(3)
        p.add_run(f"{no}. {self.sitasi(teks)}")
        return p

    # -- tabel
    def tabel(self, judul, header, baris, lebar, rata=None, ukuran=9, jaga=True, tebal_akhir=False):
        assert len(lebar) == len(header) and abs(sum(lebar) - LEBAR_TEKS) < 0.01, (judul, sum(lebar))
        assert all(len(b) == len(header) for b in baris)
        rata = rata or ["kiri"] * len(header)
        self.n_caption_tabel += 1
        nomor = self.n_caption_tabel

        cap = self.d.add_paragraph(style="Normal")
        cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        cap.paragraph_format.space_before = Pt(5)
        cap.paragraph_format.space_after = Pt(2)
        cap.paragraph_format.line_spacing = 1.0
        cap.paragraph_format.keep_with_next = True
        r1 = cap.add_run(f"Tabel {nomor}. ")
        r1.bold = True
        r1.font.size = Pt(9.5)
        r2 = cap.add_run(self.sitasi(judul))
        r2.font.size = Pt(9.5)

        t = self.d.add_table(rows=1, cols=len(header))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        tblPr = t._tbl.tblPr
        for lama in tblPr.findall(qn("w:tblW")):
            tblPr.remove(lama)
        for lama in tblPr.findall(qn("w:tblLayout")):
            tblPr.remove(lama)
        tw = OxmlElement("w:tblW")
        tw.set(qn("w:w"), str(int(sum(lebar) * 567)))
        tw.set(qn("w:type"), "dxa")
        jc = tblPr.find(qn("w:jc"))
        if jc is not None:
            jc.addprevious(tw)
        else:
            tblPr.insert(0, tw)
        b = OxmlElement("w:tblBorders")
        for sisi in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{sisi}")
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), "4")
            e.set(qn("w:space"), "0")
            e.set(qn("w:color"), "595959")
            b.append(e)
        tblPr.append(b)
        lay = OxmlElement("w:tblLayout")
        lay.set(qn("w:type"), "fixed")
        tblPr.append(lay)
        mar = OxmlElement("w:tblCellMar")
        for sisi, w in (("top", 20), ("bottom", 20), ("left", 85), ("right", 85)):
            e = OxmlElement(f"w:{sisi}")
            e.set(qn("w:w"), str(w))
            e.set(qn("w:type"), "dxa")
            mar.append(e)
        tblPr.append(mar)
        for i, kol in enumerate(t._tbl.tblGrid.gridCol_lst):
            kol.set(qn("w:w"), str(int(lebar[i] * 567)))

        def isi_cell(cell, teks, ukuran_sel, tebal, rata_sel, lebar_sel, jaga_sel):
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.alignment = RATA[rata_sel]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            p.paragraph_format.keep_with_next = jaga_sel
            r = p.add_run(self.sitasi(str(teks)))
            r.font.size = Pt(ukuran_sel)
            r.bold = tebal
            cell.width = Cm(lebar_sel)

        hdr = t.rows[0]
        trPr = hdr._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:tblHeader"))
        trPr.append(OxmlElement("w:cantSplit"))
        for i, teks in enumerate(header):
            c = hdr.cells[i]
            isi_cell(c, teks, ukuran, True, rata[i], lebar[i], jaga)
            shd(c._tc, "D9E2F3")

        for k, isi in enumerate(baris):
            row = t.add_row()
            row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
            akhir = tebal_akhir and k == len(baris) - 1
            for i, teks in enumerate(isi):
                isi_cell(row.cells[i], teks, ukuran, akhir, rata[i], lebar[i], jaga and k < len(baris) - 1)
                if akhir:
                    shd(row.cells[i]._tc, "EDF2F9")

        sp = self.d.add_paragraph(style="Normal")
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(2)
        sp.paragraph_format.line_spacing = 1.0
        sp.add_run(" ").font.size = Pt(4)
        return t

    # -- gambar
    def gambar(self, path, lebar_cm, judul):
        self.n_caption_gambar += 1
        nomor = self.n_caption_gambar
        p = self.d.add_paragraph(style="Normal")
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(5)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.keep_with_next = True
        p.add_run().add_picture(str(path), width=Cm(lebar_cm))
        cap = self.d.add_paragraph(style="Normal")
        cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(0)
        cap.paragraph_format.space_after = Pt(5)
        cap.paragraph_format.line_spacing = 1.0
        r1 = cap.add_run(f"Gambar {nomor}. ")
        r1.bold = True
        r1.font.size = Pt(9.5)
        r2 = cap.add_run(self.sitasi(judul))
        r2.font.size = Pt(9.5)

    # -- pustaka
    def daftar_pustaka(self):
        assert set(self.nomor_sitasi) == set(REFS), (
            "sitasi tanpa entri: " + ", ".join(sorted(set(self.nomor_sitasi) - set(REFS))) + "; "
            "entri tanpa sitasi: " + ", ".join(sorted(set(REFS) - set(self.nomor_sitasi)))
        )
        self.h1("Daftar Pustaka")
        for kunci, nomor in sorted(self.nomor_sitasi.items(), key=lambda kv: kv[1]):
            p = self.d.add_paragraph(style="Normal")
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.left_indent = Cm(0.85)
            p.paragraph_format.first_line_indent = Cm(-0.85)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(f"[{nomor}]\t{REFS[kunci]}")
            r.font.size = Pt(8.5)
            # tab stop di indentasi gantung menggantikan tab bawaan
            tabs = p.paragraph_format.tab_stops
            tabs.add_tab_stop(Cm(0.85))


# ---------------------------------------------------------------- isi artikel

ABSTRAK = (
    "Gateway IoT untuk irigasi pintar harus menerima data banyak node sensor, menyimpannya secara konsisten, "
    "dan tetap melayani dashboard. Artikel ini melaporkan gateway-tani, yaitu lima layanan Docker Compose pada "
    "satu VM Debian 12 dengan 2 vCPU dan 972 MiB RAM tanpa swap. Pengujian membandingkan konfigurasi baseline "
    "(MQTT 1883 tanpa TLS dan autentikasi) dengan konfigurasi optimasi yang memakai MQTT TLS 8883, autentikasi "
    "dan ACL, SQLite WAL, pengiriman batch, buffer logger, serta pembatasan log. Beban 50 node virtual selama "
    "60 detik diulang tiga kali untuk setiap kondisi. Optimasi mempertahankan throughput 49,74 pesan/detik "
    "(baseline 49,34 pesan/detik) dengan pesan hilang 0%, menurunkan tulis disk VM dari 22,60 menjadi 2,63 "
    "GiB/jam atau 88,4%, dan menurunkan latensi HTTP rata-rata dari 23,7 menjadi 13,3 ms. Seluruh container "
    "berada di bawah batas cgroup v2: puncak tertinggi 53,90 dari 128 MiB pada API, total 150,96 dari 384 MiB, "
    "swap 0, dan OOM 0. Tiga trial pemulihan menghasilkan RTO rata-rata 18,3 detik dan RPO 43,0 detik dengan "
    "jumlah baris dan SHA-256 backup serta hasil restore identik, sedangkan persistensi volume mempertahankan "
    "55.593 baris setelah container dibuat ulang. Dari sembilan temuan audit keamanan, lima tuntas, dua "
    "sebagian, satu belum ditutup, dan satu tidak dapat dimitigasi di VM SeaBIOS; demonstrasi eBPF dengan "
    "bpftrace mencatat 144 syscall write dalam lima detik. Gateway hemat sumber daya dapat dibangun dari "
    "komponen standar Linux."
)


def bagian_awal(a):
    a.judul(JUDUL)
    a.baris_tengah(PENULIS, 11, tebal=True, sesudah=2)
    a.baris_tengah(AFILIASI, 10, miring=True, sesudah=1)
    p = a.baris_tengah(NIM, 9.5, sesudah=8)
    batas_bawah(p, "7F7F7F", 6)

    h = a.d.add_paragraph(style="Normal")
    h.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h.paragraph_format.space_before = Pt(2)
    h.paragraph_format.space_after = Pt(3)
    h.paragraph_format.line_spacing = 1.0
    r = h.add_run("Abstrak")
    r.bold = True
    r.font.size = Pt(11)

    p = a.d.add_paragraph(style="Normal")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.right_indent = Cm(0.5)
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(ABSTRAK)
    r.font.size = Pt(10)

    p = a.d.add_paragraph(style="Normal")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.5)
    p.paragraph_format.right_indent = Cm(0.5)
    p.paragraph_format.line_spacing = 1.05
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("Kata kunci: ")
    r.bold = True
    r.font.size = Pt(10)
    r = p.add_run(KATA_KUNCI)
    r.font.size = Pt(10)
    r.italic = True
    batas_bawah(p, "7F7F7F", 4)


def bagian_pendahuluan(a):
    a.h1("1. Pendahuluan")
    a.par(
        "Irigasi pintar adalah penerapan smart farming yang mengandalkan node sensor untuk memantau kelembapan "
        "tanah, suhu dan kelembapan udara, serta intensitas cahaya di lahan. Data banyak node dikirim ke "
        "gateway yang menerima, menyimpan, dan menyajikan informasi melalui API maupun dashboard. Karena "
        "berjalan terus-menerus di lokasi jauh dari ruang server, gateway dituntut hemat sumber daya, tahan "
        "terhadap gangguan listrik maupun kerusakan berkas, dan tidak membuka celah keamanan yang mudah "
        "disalahgunakan [[helmiawan]]."
    )
    a.par(
        "Kegagalan gateway di lahan umumnya bersumber dari tiga hal. Pertama, memori kecil memaksa setiap proses "
        "berbagi ruang terbatas; VM uji pada proyek ini hanya memiliki 972 MiB RAM tanpa swap sehingga tidak ada "
        "ruang memindahkan halaman anonim ke disk ketika memori menipis [[silberschatz|tanenbaum|lkd-cgroup]]. "
        "Kedua, penulisan log dan basis data yang terus-menerus mempercepat keausan kartu SD; karena itu K-4 "
        "merancang pemisahan partisi data, root filesystem read-only, dan log di tmpfs dengan rotasi "
        "[[k4|lkd-ext4]]. Ketiga, broker MQTT yang terbuka tanpa autentikasi dan enkripsi membuat data sensor "
        "dapat dibaca atau dipalsukan; audit I-7 menemukan sembilan masalah keamanan pada gateway awal "
        "[[i7|oasis|mosquitto]]."
    )
    a.par(
        "Kepingan mata kuliah sebelumnya telah membahas konsep yang dibutuhkan gateway satu per satu: translasi "
        "alamat dan perbedaan MMU–MPU (I-5), simulasi page replacement (I-6), sistem berkas dan penyimpanan "
        "(K-4), perbandingan VM dan container (K-5), audit keamanan (I-7), serta sistem operasi mobile dan "
        "embedded mulai dari FreeRTOS hingga Linux tertanam (K-6) [[i5|i6|k4|k5|i7|k6|freertos|zephyr]]. "
        "Rancangan awal TBP-1 menyatukan kepingan itu menjadi lima container Docker Compose yang mengalirkan "
        "data 12 node ke SQLite. Meskipun demikian, integrasi awal belum menjawab seberapa besar beban yang "
        "dapat dilayani, berapa besar penghematan tulis disk, seberapa cepat data pulih setelah basis data "
        "rusak, dan apakah temuan keamanan benar-benar tertutup."
    )
    a.par(
        "Artikel ini menjawab empat pertanyaan: (1) bagaimana pengaruh optimasi penyimpanan, batch, buffer "
        "logger, dan pembatasan log terhadap throughput, pesan hilang, latensi, dan tulis disk pada beban 50 "
        "node; (2) apakah pemakaian memori kelima container tetap di bawah batas cgroup v2 tanpa swap; "
        "(3) seberapa cepat gateway pulih setelah basis data rusak, berapa RTO–RPO yang terukur, dan apakah "
        "hasil restore identik dengan backup; (4) temuan keamanan mana yang dapat dimitigasi dan diverifikasi "
        "di VM, serta apa yang ditunjukkan observabilitas eBPF?"
    )
    a.par(
        "Kontribusinya ada empat: prototipe gateway-tani lima container pada VM 2 vCPU dan 972 MiB RAM tanpa "
        "swap dengan batas CPU dan memori, root filesystem read-only, serta volume terpisah; evaluasi baseline "
        "versus optimasi dengan tiga ulangan per kondisi; uji pemulihan dan persistensi yang diverifikasi "
        "dengan jumlah baris dan SHA-256; dan pemetaan status sembilan temuan I-7 beserta demonstrasi eBPF. "
        "Seluruh angka berasal dari transkrip perintah pada 18 Desember 2026 di VM uas-gateway."
    )


def bagian_metode(a):
    a.h1("2. Metode")

    a.h2("2.1 Arsitektur dan alokasi sumber daya")
    a.par(
        "Pengujian dijalankan di satu VM bernama uas-gateway di atas QEMU/KVM dengan akselerasi /dev/kvm. VM "
        "memakai Debian 12, kernel 6.1.0-58-cloud-amd64, 2 vCPU, 972 MiB RAM, swap 0, disk qcow2 10 GiB, Docker "
        "CE 29.10.2, dan Compose v5.8.1. Kelima layanan didefinisikan dalam satu berkas Compose yang mengatur "
        "jaringan bridge, named volume, secret, dan healthcheck [[docker]]. Container berbagi kernel VM tetapi "
        "memiliki namespace dan cgroup sendiri sehingga lebih ringan daripada VM tambahan [[k5|lkd-cgroup]]."
    )
    a.par(
        "Gambar 1 merangkum arsitektur dan aliran data. Simulator tani-sensor mengirim payload JSON ke "
        "tani-broker pada topik tani/sensor/<node> dengan QoS 1; pada kondisi final koneksi memakai TLS port "
        "8883 dan kredensial sensor. Broker meneruskan pesan ke tani-logger yang berlangganan tani/sensor/+, "
        "lalu logger mengirim larik bacaan lewat HTTP POST ke /api/sensor/batch pada tani-api yang menyimpannya "
        "ke SQLite /data/tani.db. tani-dashboard menjalankan nginx port 8080 dengan basic auth dan mem-proxy "
        "/api/ ke tani-api [[nginx]]. Hanya port 8080 yang dipublikasikan ke host; SSH 22 tetap dibuka, "
        "sedangkan broker 8883 dan API 5000 hanya terjangkau dari jaringan internal container. Tabel 1 "
        "merangkum batas CPU, memori, user, dan penyimpanan kelima container."
    )
    a.tabel(
        "Alokasi CPU, memori, user, dan penyimpanan kelima container.",
        ["Container", "Image", "CPU", "Memori", "User", "Volume dan tmpfs"],
        [
            ["tani-broker", "eclipse-mosquitto:2", "0,25", "64 MiB", "1883:1883", "broker-data, broker-log, konfigurasi ro"],
            ["tani-api", "gateway-tani-api:1", "0,50", "128 MiB", "tani", "tani-data:/data, tani-backup:/backup, tmpfs /tmp 8 MB"],
            ["tani-dashboard", "gateway-tani-dashboard:1", "0,25", "64 MiB", "101:101", "tmpfs nginx 16+1+4 MB"],
            ["tani-logger", "gateway-tani-logger:1", "0,25", "64 MiB", "mqttlogger", "tmpfs /tmp 8 MB"],
            ["tani-sensor", "gateway-tani-sensor:1", "0,25", "64 MiB", "nodesensor", "tmpfs /tmp 8 MB"],
            ["Total", "—", "1,50 inti", "384 MiB", "—", "4 named volume"],
        ],
        lebar=[2.2, 3.6, 1.1, 1.5, 1.7, 5.9],
        rata=["kiri", "kiri", "tengah", "tengah", "kiri", "kiri"],
        ukuran=8.5, tebal_akhir=True,
    )
    a.par(
        "Total batas 1,50 inti dari 2 vCPU dan 384 MiB dari 972 MiB RAM tamu menyisakan ruang bagi kernel, "
        "Docker, page cache, dan proses lain. tani-api memperoleh batas terbesar, 128 MiB "
        "dan 0,50 CPU, karena menjalankan SQLite, server HTTP, dan proses backup. Untuk uji beban ditambahkan "
        "container sensor-load berisi 50 node virtual dengan batas 0,25 CPU dan 64 MiB. Setiap container "
        "berjalan dengan read_only: true, cap_drop ALL, dan no-new-privileges sehingga hanya path yang memang "
        "ditulis yang memperoleh volume atau tmpfs."
    )
    a.gambar(
        GAMBAR / "arsitektur-tbp2.png", 13.2,
        "Arsitektur gateway-tani final: host, VM uas-gateway, lima container, volume, port, dan perangkat klien "
        "(data pengujian, 2026).",
    )

    a.h2("2.2 Rancangan penyimpanan, keamanan, dan lapisan perangkat")
    a.par(
        "VM memakai satu partisi root ext4 /dev/vda1 berukuran 9,7 GiB. Empat named volume menyimpan data yang "
        "harus bertahan: tani-data untuk basis data, tani-backup untuk salinan, broker-data untuk persistensi "
        "Mosquitto, dan broker-log. Basis data berisi tabel node, pembacaan, aktuator, dan log_kendali; aliran "
        "50 node berinterval 1 detik menghasilkan sekitar 50 baris per detik. SQLite dijalankan dengan "
        "journal_mode=WAL, synchronous=NORMAL, timeout 10 detik, dan busy_timeout 5000 ms [[sqlite-wal]]. Mode "
        "WAL menambahkan perubahan ke berkas -wal lalu memindahkannya ke berkas utama saat checkpoint sehingga "
        "pembaca dapat berjalan bersamaan dengan satu penulis; nilai WAL dan synchronous diperiksa melalui "
        "/api/metrics."
    )
    a.par(
        "Salinan basis data tidak dibuat dengan menyalin berkas langsung karena sebagian transaksi masih berada "
        "di berkas WAL. Skrip backup_db.py memakai backup API SQLite untuk mengambil snapshot konsisten saat "
        "basis data tetap melayani penulisan, menjalankan wal_checkpoint(TRUNCATE) pada salinan, lalu mencetak "
        "jumlah baris, ukuran, durasi, dan SHA-256 [[sqlite-backup]]. Target rancangannya adalah RTO ≤ 15 menit "
        "dan RPO ≤ 1 jam untuk backup terjadwal. Agar log tidak mengancam disk, log Docker memakai json-file "
        "dengan max-size 1m dan max-file 1, log aplikasi API dan logger ditulis ke /tmp/tani di tmpfs dengan "
        "rotasi 256 KiB dan dua cadangan, dan access log nginx dimatikan."
    )
    a.par(
        "Lapisan keamanan memakai hak istimewa minimum, pemisahan akses, enkripsi transport, dan pencatatan "
        "yang cukup untuk investigasi [[silberschatz]]. Pada kondisi optimasi, Mosquitto hanya membuka "
        "listener 8883 dengan TLS 1.2 dan sertifikat CA lokal, allow_anonymous false, password_file, serta "
        "acl_file per pengguna; sensor hanya dapat menulis ke tani/sensor/+, sedangkan logger membaca "
        "tani/sensor/+ dan topik uptime broker [[mosquitto|oasis]]. UFW menerapkan deny incoming dengan hanya "
        "port 22 dan 8080 diizinkan; SSH hanya menerima kunci publik, menolak login root, membatasi "
        "MaxAuthTries 3, serta menonaktifkan X11 dan TCP forwarding. Pengguna administrator dikeluarkan dari "
        "grup docker. Dashboard dilindungi nginx auth_basic dengan /healthz tetap terbuka untuk healthcheck "
        "[[nginx]]."
    )
    a.par(
        "Lapisan perangkat mengikuti rekomendasi K-6: Zephyr untuk node sensor baru karena kernel, device tree, "
        "dan subsistemnya dapat dikonfigurasi per papan, FreeRTOS untuk node ber-RAM sangat kecil yang terikat "
        "SDK vendor, dan Linux tertanam di gateway karena menuntut MMU, jaringan, serta penyimpanan lengkap "
        "[[k6|freertos|zephyr|i5]]. Karena tidak ada papan mikrokontroler fisik, node disimulasikan oleh "
        "container tani-sensor. Mode reguler menjalankan 12 thread N01–N12 berinterval 2 detik, sedangkan uji "
        "beban menambahkan container sensor-load berisi 50 node virtual berinterval 1 detik. Setiap node "
        "memakai koneksi MQTT sendiri, QoS 1, keepalive 30 detik, dan payload JSON berisi node, zona, suhu, "
        "kelembapan_udara, kelembapan_tanah, cahaya, serta waktu_node."
    )

    a.h2("2.3 Skenario dan prosedur pengujian")
    a.par(
        "Pengujian membandingkan dua kondisi. Baseline adalah stack TBP-1 dengan MQTT 1883 tanpa TLS dan "
        "autentikasi, tanpa WAL, tanpa batas log, dan tanpa hardening container. Optimasi memakai TLS 8883, "
        "autentikasi dan ACL, SQLite WAL, endpoint batch, buffer logger, batas log, serta kontrol keamanan "
        "container. Perbedaan itu disengaja agar sistem final ikut teruji, tetapi berarti baseline dan optimasi "
        "tidak hanya berbeda pada satu variabel. Pengujian dijalankan pada 18 Desember 2026 di VM yang sama: "
        "baseline pukul 06.36–06.40 WIB dan optimasi pukul 06.46–06.50 WIB."
    )
    a.par(
        "Uji beban menjalankan 50 node virtual berinterval 1 detik selama 60 detik, diulang tiga kali untuk "
        "setiap kondisi. Throughput dihitung dari selisih pesan yang diterima logger dibagi durasi pengukuran, "
        "dengan buffer awal diperhitungkan agar pesan yang belum tersimpan tidak dihitung hilang. Tulis disk "
        "dibaca dari /proc/diskstats /dev/vda1 yang mencakup seluruh VM, bukan hanya berkas basis data. Latensi "
        "diukur dari 10 permintaan /api/status dan 10 permintaan /api/data per ulangan melalui nginx, lalu "
        "dilaporkan rata-rata, median, dan maksimum. Pemakaian CPU diambil dari docker stats setiap 5 detik."
    )
    a.par(
        "Pemakaian memori dibaca dari berkas cgroup v2 setiap container: memory.max sebagai batas keras, "
        "memory.peak sebagai puncak sejak container dibuat, memory.swap.current, dan memory.events untuk "
        "oom_kill [[lkd-cgroup]]. Nilai memory.peak dipakai karena docker stats mengambil sampel berkala "
        "sehingga lonjakan singkat dapat terlewat. Kondisi memori VM diperiksa dengan free -m dan /proc/swaps."
    )
    a.par(
        "Setiap trial pemulihan membuat backup online, membiarkan sensor menulis sekitar 30 detik, menimpa 4096 "
        "byte pertama tani.db dengan data acak, menghapus berkas -wal dan -shm, menghentikan API, memulihkan "
        "salinan ke volume, dan menyalakan kembali container. RPO dihitung dari akhir backup sampai gangguan, "
        "sedangkan RTO dihitung dari gangguan sampai API sehat dan hasil restore terverifikasi melalui jumlah "
        "baris, SHA-256, respons HTTP, dan pertumbuhan baris baru. Uji persistensi menjalankan compose down "
        "tanpa flag -v lalu compose up; operasi ini menghapus container dan jaringan tetapi mempertahankan "
        "named volume."
    )
    a.par(
        "Audit keamanan dijalankan dua kali, sebelum perubahan pukul 06.24 WIB dan sesudah hardening pukul "
        "06.45 WIB, mencakup listener MQTT, publish dan subscribe anonim, akses TLS dengan kredensial, "
        "password salah, dashboard dengan dan tanpa autentikasi, identitas container, read-only rootfs, "
        "cap_drop, security_opt, sshd -T, UFW, grup docker, dan batas log. Demonstrasi tren sistem operasi "
        f"memakai bpftrace {a.data['bpftrace']} pada tracepoint syscalls:sys_enter_write selama lima detik "
        "untuk menghitung syscall write per nama proses [[gregg|lkd-bpf]]. Tabel 2 merangkum skenario dan cara "
        "ukurnya."
    )
    a.tabel(
        "Skenario pengujian, cara ukur dan metrik, serta jumlah pengulangan.",
        ["Skenario", "Cara ukur dan metrik", "Ulangan"],
        [
            ["Beban 50 node", "Logger /metrics, /api/metrics, /proc/diskstats, docker stats tiap 5 detik; "
             "throughput, pesan hilang 0%, tulis disk per jam, latensi HTTP rata-rata dan ekor", "3× tiap kondisi"],
            ["Memori dan swap", "cgroup v2 memory.max, memory.peak, memory.events, memory.swap.current, free -m; "
             "puncak di bawah batas, swap 0, oom_kill 0", "1× setelah beban"],
            ["Pemulihan basis data", "Backup online, tulis 30 detik, timpa tani.db 4096 byte acak, restore; "
             "RTO dan RPO terukur, jumlah baris dan SHA-256 cocok", "3 trial"],
            ["Persistensi volume", "compose down tanpa -v lalu compose up; selisih baris 0, volume tetap", "1×"],
            ["Hardening I-7", "Audit sebelum/sesudah: ss, ufw, sshd -T, docker inspect, uji akses; "
             "minimal 5 temuan dimitigasi dan terverifikasi", "2× (pra–pasca)"],
            ["Kajian tren eBPF", "bpftrace sys_enter_write 5 detik; hitungan syscall write per proses", "1× opsional"],
        ],
        lebar=[2.8, 10.4, 2.8],
        rata=["kiri", "kiri", "tengah"],
        ukuran=8.5, jaga=False,
    )


def bagian_hasil(a):
    D, K = a.data, a.data["K"]
    a.h1("3. Hasil")

    a.h2("3.1 Kinerja, memori, dan log")
    a.par(
        f"Pada beban 50 node, throughput kedua kondisi hampir sama, yaitu {K['tp_b']} pesan/detik pada baseline "
        f"dan {K['tp_o']} pesan/detik pada optimasi (naik {K['tp_pct'].lstrip('+')}). Angka tersebut mendekati "
        "beban yang ditawarkan, 50 pesan/detik, sehingga optimasi tidak menambah kapasitas jaringan melainkan "
        f"mempertahankan throughput yang ada. Pesan hilang {K['loss_o']}% pada kedua kondisi dan tidak ada "
        "kegagalan pengiriman sensor. Perubahan yang paling menonjol ada pada tulis disk: rata-rata "
        f"{K['disk60_b']} MiB per jendela 60 detik pada baseline turun menjadi {K['disk60_o']} MiB, atau dari "
        f"{K['diskh_b']} menjadi {K['diskh_o']} GiB per jam, setara penurunan {K['diskh_pct'].lstrip(MINUS)} "
        "(Tabel 3 dan Gambar 2)."
    )
    a.par(
        f"Latensi menunjukkan pola berbeda. Rata-rata latensi HTTP turun dari {K['lat_b']} menjadi {K['lat_o']} "
        f"ms ({K['lat_pct']}), tetapi median hampir tidak berubah, dari {K['med_b']} menjadi {K['med_o']} ms "
        f"({K['med_pct']}). Penurunan rata-rata terutama berasal dari hilangnya ekor {K['maks_b']} ms pada "
        "baseline: dua dari tiga ulangan baseline memiliki permintaan sekitar 341–342 ms, sedangkan maksimum "
        f"ketiga ulangan optimasi hanya {K['maks_o_min']}–{K['maks_o']} ms. Optimasi karena itu lebih banyak "
        f"mengurangi variasi ekor daripada mempercepat permintaan tipikal. CPU rata-rata API turun dari "
        f"{K['cpuapi_b']}% menjadi {K['cpuapi_o']}% dan CPU logger dari {K['cpulog_b']}% menjadi "
        f"{K['cpulog_o']}%, sementara CPU sensor-load naik dari {K['cpusen_b']}% menjadi {K['cpusen_o']}% "
        "karena beban TLS dan autentikasi."
    )
    a.tabel(
        "Perbandingan kinerja baseline dan optimasi (rata-rata tiga ulangan, beban 50 node selama 60 detik).",
        ["Metrik", "Baseline", "Optimasi", "Perubahan"],
        [
            ["Throughput (pesan/detik)", K["tp_b"], K["tp_o"], K["tp_pct"]],
            ["Pesan hilang (%)", K["loss_b"], K["loss_o"], "0,00 poin"],
            ["Tulis disk per 60 detik (MiB)", K["disk60_b"], K["disk60_o"], K["disk60_pct"]],
            ["Tulis disk per jam (GiB)", K["diskh_b"], K["diskh_o"], K["diskh_pct"]],
            ["Latensi rata-rata (ms)", K["lat_b"], K["lat_o"], K["lat_pct"]],
            ["Latensi median (ms)", K["med_b"], K["med_o"], K["med_pct"]],
            ["Latensi maksimum (ms)", K["maks_b"], K["maks_o"], K["maks_pct"]],
            ["CPU API rata-rata (%)", K["cpuapi_b"], K["cpuapi_o"], K["cpuapi_pct"]],
            ["CPU logger rata-rata (%)", K["cpulog_b"], K["cpulog_o"], K["cpulog_pct"]],
        ],
        lebar=[6.4, 2.9, 2.9, 3.8],
        rata=["kiri", "tengah", "tengah", "tengah"],
        ukuran=9,
    )
    a.gambar(
        GAMBAR / "kinerja-tbp2.png", 14.8,
        "Perbandingan throughput, tulis disk, dan latensi HTTP rata-rata antara baseline dan optimasi "
        "(rata-rata tiga ulangan; data pengujian, 2026).",
    )
    M = D["mem"]
    a.par(
        "Pemakaian memori setelah beban dirangkum pada Tabel 4. Seluruh container berada di bawah batas "
        f"memory.max. Puncak tertinggi terjadi pada tani-api, yaitu {M['api'][1]} dari {M['api'][0]} MiB "
        f"({M['api'][2]}), disusul tani-logger {M['logger'][1]} dari {M['logger'][0]} MiB ({M['logger'][2]}), "
        f"tani-sensor {M['sensor'][1]} dari {M['sensor'][0]} MiB ({M['sensor'][2]}), tani-broker {M['broker'][1]} "
        f"dari {M['broker'][0]} MiB ({M['broker'][2]}), dan tani-dashboard {M['dashboard'][1]} dari "
        f"{M['dashboard'][0]} MiB ({M['dashboard'][2]}). Total puncak kelima container {M['total'][1]} dari "
        f"{M['total'][0]} MiB ({M['total'][2]}). Nilai memory.swap.current dan oom_kill bernilai nol pada semua "
        "container. Pada waktu pengukuran, free -m mencatat 972 MiB total, 485 MiB used, 529 MiB buff/cache, "
        "487 MiB available, dan swap 0."
    )
    a.tabel(
        "Puncak memori cgroup v2 setelah beban 50 node.",
        ["Container", "Batas (MiB)", "Puncak (MiB)", "Puncak/batas", "swap.current", "oom_kill"],
        [
            ["tani-broker", M["broker"][0], M["broker"][1], M["broker"][2], "0", "0"],
            ["tani-api", M["api"][0], M["api"][1], M["api"][2], "0", "0"],
            ["tani-dashboard", M["dashboard"][0], M["dashboard"][1], M["dashboard"][2], "0", "0"],
            ["tani-logger", M["logger"][0], M["logger"][1], M["logger"][2], "0", "0"],
            ["tani-sensor", M["sensor"][0], M["sensor"][1], M["sensor"][2], "0", "0"],
            ["Total", M["total"][0], M["total"][1], M["total"][2], "0", "0"],
        ],
        lebar=[3.4, 2.3, 2.5, 2.6, 2.6, 2.6],
        rata=["kiri", "tengah", "tengah", "tengah", "tengah", "tengah"],
        ukuran=9, tebal_akhir=True,
    )
    a.par(
        "Snapshot log setelah optimasi menunjukkan batas dan rotasi aktif. Log container terbesar adalah "
        "json-file tani-broker 157.328 byte, diikuti tani-dashboard 1.446 byte, tani-sensor 908 byte, "
        "tani-logger 290 byte, dan tani-api 149 byte; api.log di tmpfs 48.229 byte dan logger.log 0 byte. Basis "
        "data terkonfirmasi berjalan pada mode WAL dengan synchronous=1. Angka ini snapshot satu titik waktu, "
        "bukan deret waktu, sehingga tidak dipakai untuk menghitung kontribusi log terhadap penurunan tulis "
        "disk secara terpisah."
    )

    a.h2("3.2 Pemulihan dan persistensi")
    a.par(
        "Hasil tiga trial pemulihan dirangkum pada Tabel 5. Salinan backup berisi 54.933 sampai 55.077 baris, dan "
        "data baru yang masuk setelah backup lalu hilang ketika restore berjumlah 242–252 baris. Rata-rata RPO "
        f"{koma(a.data['rpo_rata'], 3)} detik dan rata-rata RTO {koma(a.data['rto_rata'], 3)} detik, dengan waktu "
        f"copy/restore rata-rata {koma(a.data['copy_rata'], 3)} detik. Ketiga trial menghasilkan jumlah baris dan "
        "SHA-256 yang cocok antara backup dan hasil restore, API membalas HTTP 200, dan 36 baris baru masuk "
        "setelah layanan dinyalakan kembali. Nilai RPO tersebut adalah jarak dari backup ke gangguan pada "
        "percobaan dengan jeda 30 detik, bukan interval backup produksi."
    )
    a.tabel(
        "Hasil tiga trial pemulihan basis data.",
        ["Trial", "Baris backup", "Baris baru setelah backup", "RPO (detik)", "RTO (detik)",
         "Copy/restore (detik)", "Verifikasi"],
        [[str(x["trial"]), f"{x['baris']:,}".replace(",", "."), str(x["baru"]), koma(x["rpo"], 3),
          koma(x["rto"], 3), koma(x["copy"], 3), "SHA cocok, HTTP 200"] for x in a.data["pulih"]],
        lebar=[1.2, 2.3, 2.9, 2.2, 2.2, 2.5, 2.7],
        rata=["tengah", "tengah", "tengah", "tengah", "tengah", "tengah", "kiri"],
        ukuran=8.5,
    )
    P = a.data["persist"]
    sebelum = f"{P['sebelum']:,}".replace(",", ".")
    a.par(
        "Uji persistensi menjalankan compose down tanpa -v kemudian compose up. Jumlah baris pembacaan tetap "
        f"{sebelum} sebelum dan sesudah operasi, dengan selisih 0 baris, dan keempat named volume tetap ada. "
        f"Dashboard menolak akses tanpa kredensial dengan HTTP {P['tanpa_auth']} dan menerima kredensial dengan "
        f"HTTP {P['dengan_auth']}. Basis data tetap berjalan pada mode WAL dengan synchronous={P['synchronous']}, "
        f"{P['sensor']} sensor membuka koneksi TLS setelah restart, dan buffer logger berisi {P['buffer']} pesan. "
        "Hasil ini menunjukkan bahwa siklus hidup container terpisah dari volume data, sedangkan log di tmpfs "
        "memang hilang ketika container berhenti."
    )

    a.h2("3.3 Hardening sembilan temuan I-7")
    a.par(
        "Audit sebelum hardening mencatat sembilan temuan pada gateway awal; Tabel 6 memetakan setiap temuan ke "
        "mitigasi dan statusnya. Lima temuan tuntas: akses MQTT anonim (F-01), dashboard tanpa autentikasi "
        "(F-03), container dashboard berjalan sebagai root (F-04), tidak adanya firewall (F-05), serta "
        "konfigurasi SSH longgar dan keanggotaan pengguna di grup docker (F-07). Dua temuan sebagian: F-02 "
        "karena MQTT sudah TLS 8883 tetapi dashboard masih HTTP di belakang basic auth, dan F-09 karena log "
        "koneksi serta rotasi sudah ada tetapi rate limit dan IDS belum tersedia. F-08 belum ditutup karena "
        "header versi server dan security header belum diatur, sedangkan F-06 tidak dapat dimitigasi di VM "
        "karena Secure Boot menuntut rantai kepercayaan firmware dan VM memakai SeaBIOS tanpa efivars."
    )
    a.tabel(
        "Status hardening sembilan temuan audit keamanan I-7.",
        ["ID", "Temuan", "Mitigasi utama", "Status"],
        [
            ["F-01", "MQTT anonim, tanpa password dan ACL",
             "allow_anonymous false, password_file, ACL per pengguna", "Tuntas"],
            ["F-02", "MQTT dan dashboard tanpa enkripsi",
             "MQTT TLS 1.2 di 8883 dengan CA lokal; dashboard tetap HTTP + auth", "Sebagian"],
            ["F-03", "Dashboard tanpa autentikasi", "nginx auth_basic; /healthz tetap terbuka", "Tuntas"],
            ["F-04", "Dashboard berjalan sebagai root",
             "UID 101, read-only, cap_drop ALL, no-new-privileges", "Tuntas"],
            ["F-05", "Tanpa firewall, port terbuka lebar",
             "UFW deny incoming, hanya 22 dan 8080; broker dan API internal", "Tuntas"],
            ["F-06", "Secure Boot tidak aktif, firmware legacy",
             "Tidak dapat diaktifkan dari dalam VM SeaBIOS", "Tidak dapat di VM"],
            ["F-07", "SSH longgar dan user di grup docker",
             "MaxAuthTries 3, PermitRootLogin no, password no, X11/TCP forwarding no, keluar dari grup docker",
             "Tuntas"],
            ["F-08", "Information disclosure",
             "Header versi dan security header belum diatur", "Belum"],
            ["F-09", "Tanpa rate limit, log keamanan, IDS",
             "connection_messages true, log notice, rotasi API; rate limit dan IDS belum ada", "Sebagian"],
        ],
        lebar=[1.1, 3.6, 8.3, 3.0],
        rata=["tengah", "kiri", "kiri", "kiri"],
        ukuran=8.5, jaga=False,
    )
    a.par(
        "Audit juga mencatat bahwa pengguna administrator sudah keluar dari grup docker tetapi masih memakai "
        "sudo untuk menjalankan Docker, sehingga akses langsung ke socket Docker berkurang tanpa menghapus "
        "kemampuan administrator. Private key broker juga masih berizin 0644 di host karena bind mount "
        "mempertahankan permission, sehingga deployment nyata memerlukan secret dengan kepemilikan yang benar."
    )

    a.h2("3.4 Demonstrasi eBPF")
    E = a.data["ebpf"]
    tot = a.data["ebpf_total"]
    a.par(
        f"Demonstrasi eBPF memakai bpftrace {a.data['bpftrace']} pada tracepoint syscalls:sys_enter_write "
        f"selama lima detik. Tabel 7 menunjukkan {tot} write tercatat: python {E['python']} "
        f"({koma(E['python'] / tot * 100, 1)}%), mosquitto {E['mosquitto']} ({koma(E['mosquitto'] / tot * 100, 1)}%), "
        f"containerd {E['containerd']} ({koma(E['containerd'] / tot * 100, 1)}%), dockerd {E['dockerd']} "
        f"({koma(E['dockerd'] / tot * 100, 1)}%), dan containerd-shim {E['containerd-shim']} "
        f"({koma(E['containerd-shim'] / tot * 100, 1)}%). Proses python mencakup API, logger, dan sensor, "
        "sedangkan mosquitto mencatat log koneksi. Hitungan ini sampel lima detik, bukan total syscall seluruh "
        "sistem, dan tidak menggantikan pengukuran tulis disk pada Tabel 3."
    )
    urut = ["python", "mosquitto", "containerd", "dockerd", "containerd-shim"]
    a.tabel(
        "Hitungan syscall write per proses dari demo bpftrace lima detik.",
        ["Proses", "Write tercatat", "Proporsi"],
        [[n, str(E[n]), koma(E[n] / tot * 100, 1) + "%"] for n in urut] + [["Total", str(tot), "100,0%"]],
        lebar=[5.4, 5.3, 5.3],
        rata=["kiri", "tengah", "tengah"],
        ukuran=9, tebal_akhir=True,
    )


def bagian_pembahasan(a):
    K = a.data["K"]
    a.h1("4. Pembahasan")

    a.h2("4.1 Kaitan hasil dengan konsep sistem operasi")
    a.par(
        "Hasil pengujian memperlihatkan bagaimana memori virtual bekerja pada gateway bersumber daya terbatas. "
        "Linux memberi setiap proses ruang alamat virtual yang dipetakan MMU ke halaman fisik, dan demand "
        "paging memuat halaman saat pertama disentuh [[silberschatz|tanenbaum|i5]]. Pada VM tanpa swap, tidak "
        "ada halaman anonim yang dapat dipindahkan ke disk sehingga perilakunya berbeda dari I-6 yang "
        "menyimulasikan page replacement [[i6]]. Container tidak menjalankan kernel kedua; isolasi memorinya "
        "ditegakkan cgroup v2 melalui memory.max sebagai batas keras dan memory.events sebagai pencatat "
        "oom_kill [[lkd-cgroup]], sehingga ukuran working set setiap layanan harus lebih kecil daripada "
        "batasnya. Pada beban 50 node, puncak tertinggi hanya 53,90 dari 128 MiB pada API dan total 150,96 dari "
        "384 MiB, dengan swap 0 dan OOM 0. Angka ini menunjukkan beban 50 node belum menekan alokasi memori "
        "sampai batas dan bukan jaminan untuk 500 node atau payload yang jauh lebih besar."
    )
    a.par(
        "Penurunan tulis disk 88,4% dapat dijelaskan oleh beberapa mekanisme yang bekerja bersamaan "
        "[[sqlite-wal|lkd-ext4|k4]]. Mode rollback journal menulis halaman lama ke journal sebelum halaman baru "
        "masuk ke berkas utama, sedangkan mode WAL menambahkan frame perubahan ke berkas -wal dan "
        "memindahkannya saat checkpoint sehingga satu transaksi tidak perlu menulis dua salinan halaman. Batch "
        "25 bacaan atau 1000 ms mengurangi jumlah commit dan permintaan HTTP, buffer logger menahan bacaan "
        "sementara, dan batas json-file 1 MiB serta rotasi log di tmpfs mencegah pertumbuhan log tanpa batas. "
        "Karena semua perubahan diterapkan bersama, kontribusi masing-masing faktor tidak dapat dipisahkan "
        f"tanpa uji ablasi. Dari {K['diskh_b']} menjadi {K['diskh_o']} GiB per jam berarti sekitar "
        f"{K['hemat_gib_jam']} GiB lebih sedikit ditulis setiap jam, atau sekitar {K['hemat_gib_hari']} GiB per "
        "hari bila beban dipertahankan; ekstrapolasi ini hanya ilustrasi karena pengujian berlangsung 60 detik "
        "per ulangan."
    )
    a.par(
        f"Pada sisi latensi, median yang hampir tetap ({K['med_b']} menjadi {K['med_o']} ms) menunjukkan "
        "permintaan biasa tidak menjadi lebih cepat secara berarti, sedangkan rata-rata turun karena ekor 342,3 "
        "ms pada baseline tidak muncul pada optimasi. Kami tidak dapat memastikan penyebab outlier baseline "
        "(checkpoint, commit, cold cache, atau gangguan host) karena tidak ada trace per permintaan; yang dapat "
        "disimpulkan adalah variasi ekor jauh lebih kecil pada kondisi optimasi."
    )
    a.par(
        "Arsitektur memakai dua tingkat isolasi: VM membatasi host melalui QEMU/KVM, sedangkan lima container "
        "berbagi kernel tamu tetapi memiliki namespace dan cgroup sendiri [[k5|docker|lkd-cgroup]]. Batas "
        "deploy.resources pada Compose diteruskan menjadi batas cgroup v2, dan total 1,50 inti dari 2 vCPU "
        "menyisakan ruang bagi proses sistem. Root filesystem read-only, cap_drop ALL, dan no-new-privileges "
        "mengurangi dampak bila salah satu layanan dieksploitasi."
    )
    a.par(
        "Pemulihan bergantung pada konsistensi salinan, bukan sekadar kecepatan menyalin berkas. Backup API "
        "SQLite membaca snapshot konsisten saat basis data tetap melayani penulisan, lalu salinannya "
        "di-checkpoint dan dihitung SHA-256 [[sqlite-backup|sqlite-wal]]. Ketiga trial menghasilkan jumlah "
        f"baris dan SHA yang cocok, RTO {koma(a.data['rto_rata'], 3)} detik yang terdiri atas copy/restore "
        f"sekitar {koma(a.data['copy_rata'], 2)} detik ditambah startup dan verifikasi, serta RPO "
        f"{koma(a.data['rpo_rata'], 3)} detik dari 242–252 baris yang masuk setelah backup. Yang dibuktikan "
        "adalah prosedur dan alat ukur, bukan jaminan kehilangan data maksimal satu jam. Uji persistensi juga "
        "membuktikan pemisahan siklus hidup container dan named volume: compose down tanpa -v mempertahankan "
        "55.593 baris pada tani-data, sedangkan log di tmpfs hilang bersama container."
    )
    a.par(
        "Hardening menutup lima temuan penuh, yaitu akses MQTT anonim, dashboard tanpa login, container root, "
        "firewall, dan SSH. Prinsip hak istimewa minimum, pemisahan akses, enkripsi transport, dan pencatatan "
        "terlihat pada allow_anonymous false, ACL per pengguna, TLS 1.2, UFW, SSH kunci publik, serta basic "
        "auth nginx [[silberschatz|mosquitto|oasis|nginx|i7]]. Klaim yang jujur adalah peningkatan yang "
        "terverifikasi, bukan gateway bebas risiko: dashboard masih HTTP sehingga kredensial basic auth dapat "
        "terlihat di jaringan yang tidak terenkripsi (F-02), header versi dan security header belum diatur "
        "(F-08), rate limit dan IDS belum ada (F-09), Secure Boot tidak dapat diaktifkan di VM SeaBIOS (F-06), "
        "dan private key broker masih berizin 0644 di host."
    )
    a.par(
        "Demonstrasi eBPF menunjukkan atribusi syscall write per proses dapat dilakukan tanpa mengubah kode "
        "aplikasi melalui program terverifikasi pada tracepoint yang menyimpan hasil di map [[gregg|lkd-bpf]]. "
        "bpftrace memisahkan kontribusi python, mosquitto, containerd, dockerd, dan containerd-shim, tetapi "
        "belum membedakan write ke tani.db, log, socket, dan pipe serta belum mengukur overhead; demo lima "
        "detik ini karena itu bukan sensor produksi. Pada lapisan perangkat, simulator Python mewakili pola "
        "lalu lintas, ukuran payload, dan jumlah node, bukan konsumsi memori firmware Zephyr atau FreeRTOS pada "
        "papan nyata [[k6|zephyr|freertos]]. QoS 1 bersifat at-least-once dan logger belum mendeduplikasi "
        "berdasarkan ID pesan, sehingga duplikat dapat muncul pada retransmisi [[oasis]]."
    )

    a.h2("4.2 Keterbatasan")
    a.par("Hasil artikel ini perlu dibaca dengan mempertimbangkan keterbatasan berikut.")
    butir = [
        "Baseline dan optimasi berbeda pada beberapa variabel sekaligus (TLS, autentikasi, ACL, WAL, batch, "
        "buffer, batas log, hardening), sehingga selisih kinerja tidak dapat diatribusikan ke satu perubahan.",
        "Pengujian hanya pada satu VM (2 vCPU, 972 MiB RAM, swap 0, disk qcow2) dengan latensi melalui "
        "localhost dan nginx, bukan jaringan lahan; hasilnya tidak otomatis berlaku untuk server besar, "
        "jaringan seluler, atau kartu SD yang aus.",
        "Durasi 60 detik dan tiga ulangan cukup untuk membandingkan kondisi, tetapi tidak menangkap pola "
        "harian, checkpoint jangka panjang, atau kebocoran memori lambat; urutan baseline lalu optimasi tidak "
        "diacak.",
        "Sensor adalah simulator Python sehingga konsumsi CPU dan RAM-nya tidak mewakili firmware Zephyr atau "
        "FreeRTOS; QoS 1 memungkinkan duplikat dan duplikasi tidak diukur terpisah.",
        "Tulis disk diukur dari /proc/diskstats seluruh /dev/vda1 yang mencakup Docker, log, basis data, dan "
        "proses lain; snapshot log hanya satu titik waktu setelah optimasi.",
        "Uji pemulihan hanya merusak 4096 byte pertama tani.db dan menghapus -wal/-shm, tidak mencakup "
        "kehilangan seluruh volume, kerusakan disk fisik, atau mati daya saat checkpoint; RPO 43 detik berasal "
        "dari percobaan berjeda 30 detik, bukan jaminan backup terjadwal.",
        "Hardening belum selesai: dashboard masih HTTP, F-08 belum ditutup, F-09 belum memiliki rate limit atau "
        "IDS, F-06 tidak dapat dimitigasi di VM SeaBIOS, dan private key broker masih 0644 di host.",
        "Gambar bukti merupakan render transkrip, bukan tangkapan layar desktop, dan demo eBPF hanya lima detik "
        "tanpa pengukuran overhead.",
    ]
    for i, teks in enumerate(butir, start=1):
        a.butir(i, teks)


def bagian_kesimpulan(a):
    a.h1("5. Kesimpulan")
    a.par(
        "Pengujian gateway-tani lima container pada VM Debian 12 dengan 2 vCPU dan 972 MiB RAM tanpa swap "
        "menjawab empat pertanyaan penelitian."
    )
    a.butir(
        1,
        "Optimasi penyimpanan, batch, buffer logger, dan pembatasan log mempertahankan throughput 49,74 "
        "pesan/detik (baseline 49,34 pesan/detik) dengan pesan hilang 0%, menurunkan tulis disk dari 22,60 "
        "menjadi 2,63 GiB/jam (−88,4%), dan menurunkan latensi HTTP rata-rata dari 23,7 menjadi 13,3 ms; "
        "penurunan latensi terutama berasal dari hilangnya ekor 342 ms, sedangkan median relatif tetap "
        "(12,6 menjadi 13,1 ms).",
    )
    a.butir(
        2,
        "Seluruh container berada di bawah batas cgroup v2: puncak tertinggi 53,90 dari 128 MiB pada API, total "
        "150,96 dari 384 MiB, swap 0, dan oom_kill 0.",
    )
    a.butir(
        3,
        "Prosedur backup dan restore konsisten pada tiga trial dengan RTO rata-rata 18,255 detik dan RPO "
        "43,047 detik, jumlah baris dan SHA-256 cocok, API kembali HTTP 200, dan 36 baris baru masuk setelah "
        "restart; persistensi volume terbukti dengan selisih 0 baris dari 55.593 baris setelah compose down "
        "tanpa -v dan compose up.",
    )
    a.butir(
        4,
        "Lima temuan I-7 tuntas, dua sebagian, satu belum, dan satu tidak dapat dimitigasi di VM; demo eBPF "
        "bpftrace mencatat 144 syscall write dalam lima detik (python 52, mosquitto 48, containerd 24, dockerd "
        "11, containerd-shim 9).",
    )
    a.par(
        "Rekomendasi berikutnya: mengaktifkan HTTPS pada dashboard serta menutup F-08 dan F-09 dengan header "
        "keamanan, rate limit, dan log terpusat; menjadwalkan backup berkala di luar VM dan rutin menguji "
        "restore; mengganti kredensial demo dan memindahkan private key ke secret berizin benar; menguji beban "
        "100–250 node, kehilangan daya, dan duplikasi QoS 1; serta memperdalam probe eBPF hingga tingkat berkas "
        "atau fsync dengan pengukuran overhead. Dengan keterbatasan tersebut, gateway-tani layak sebagai alat "
        "belajar dan prototipe, tetapi belum untuk perangkat produksi tanpa audit ulang."
    )


def bagian_ai(a):
    a.h1("Pernyataan Penggunaan AI Generatif")
    a.par(
        "Draf teks, tata letak, dan skrip pembangun dokumen artikel ini disiapkan dengan bantuan AI generatif, "
        "yaitu GPT-6.3 Astra (OpenAI). Bantuan tersebut tidak menggantikan pelaksanaan pengujian di VM: seluruh "
        "perintah dijalankan pada VM uas-gateway dan seluruh angka pada artikel diverifikasi terhadap berkas "
        "transkrip di bukti-tbp2/ serta laporan TBP-2. Penulis bertanggung jawab atas isi artikel."
    )


# ---------------------------------------------------------------- utama

def main():
    jumlah_kata = len(ABSTRAK.split())
    assert 150 <= jumlah_kata <= 250, f"abstrak {jumlah_kata} kata (harus 150–250)"
    data = ambil_data()
    a = Artikel(data)
    bagian_awal(a)
    bagian_pendahuluan(a)
    bagian_metode(a)
    bagian_hasil(a)
    bagian_pembahasan(a)
    bagian_kesimpulan(a)
    bagian_ai(a)
    a.daftar_pustaka()
    assert a.n_caption_tabel == 7, a.n_caption_tabel
    assert a.n_caption_gambar == 2, a.n_caption_gambar
    a.d.save(KELUARAN)
    print(f"Abstrak: {jumlah_kata} kata")
    print(f"Sitasi: {len(a.nomor_sitasi)} entri dipakai dari {len(REFS)} entri pustaka")
    print(f"Tabel: {a.n_caption_tabel}, Gambar: {a.n_caption_gambar}")
    print(f"Ditulis: {KELUARAN} ({KELUARAN.stat().st_size} byte)")


if __name__ == "__main__":
    main()
