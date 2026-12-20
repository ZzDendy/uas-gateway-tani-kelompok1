#!/usr/bin/env python3
"""Merakit naskah video TBP-2 menjadi PDF siap cetak.

Sumber tunggal isi: dokumen/naskah-video-tbp2.md. DOCX sementara dibuat di
-direktori temp lalu dikonversi LibreOffice memakai template laporan UAS
(Letter, header, nomor halaman), sehingga rupa PDF setara laporan TBP-2.

Pemakaian:
    /home/dendy/Documents/Tugas/SO/.venv/bin/python dokumen/buat_naskah_pdf.py

Keluaran:
    dokumen/naskah-video-tbp2.pdf
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AKAR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(AKAR.parent / "tools"))
import docx_kit as dk  # noqa: E402

SUMBER = AKAR / "dokumen" / "naskah-video-tbp2.md"
VIDEO = AKAR / "dokumen" / "TBP-2_Video_Dasar_Kelompok1.mp4"
KELUARAN = AKAR / "dokumen" / "naskah-video-tbp2.pdf"
TEMPLATE = Path(
    "/home/dendy/Documents/Tugas/_lms/SO IF-IIIC/UAS/Template Laporan Proyek UAS.docx"
)

MONO = "DejaVu Sans Mono"
BIRU = RGBColor(0x1F, 0x38, 0x64)
ABU = RGBColor(0x59, 0x59, 0x59)
TINTA = RGBColor(0x1B, 0x2A, 0x41)
HIJAU = RGBColor(0x1F, 0x6F, 0x3C)

URUTAN_PPR = [
    "pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr",
    "widowControl", "numPr", "suppressLineNumbers", "pBdr", "shd", "tabs",
    "suppressAutoHyphens", "kinsoku", "wordWrap", "overflowPunct",
    "topLinePunct", "autoSpaceDE", "autoSpaceDN", "bidi", "adjustRightInd",
    "snapToGrid", "spacing", "ind", "contextualSpacing", "mirrorIndents",
    "suppressOverlap", "jc", "textDirection", "textAlignment",
    "textboxTightWrap", "outlineLvl", "divId", "cnfStyle", "rPr", "sectPr",
    "pPrChange",
]


def angka_id(x, n=1):
    """Format angka desimal gaya Indonesia (koma)."""
    return f"{x:,.{n}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def ukuran_video():
    if not VIDEO.exists():
        raise SystemExit(f"video dasar tidak ada: {VIDEO}")
    keluaran = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,avg_frame_rate",
            "-show_entries", "format=duration", "-of", "json", str(VIDEO),
        ],
        text=True,
    )
    data = json.loads(keluaran)
    aliran = data["streams"][0]
    pembilang, penyebut = aliran["avg_frame_rate"].split("/")
    fps = int(round(int(pembilang) / int(penyebut)))
    return (
        float(data["format"]["duration"]),
        int(aliran["width"]),
        int(aliran["height"]),
        fps,
    )


def sisip_pPr(pPr, elm):
    """Sisipkan elemen pPr pada urutan skema OOXML yang benar."""
    nama = elm.tag.split("}")[-1]
    posisi = URUTAN_PPR.index(nama)
    for anak in pPr:
        anak_nama = anak.tag.split("}")[-1]
        if anak_nama in URUTAN_PPR and URUTAN_PPR.index(anak_nama) > posisi:
            anak.addprevious(elm)
            return
    pPr.append(elm)


def tambah_inline(p, teks, ukuran=11, tebal=False, miring=False, warna=None):
    """Tulis teks Markdown ringan: `kode` jadi mono, sisanya teks biasa."""
    for bagian in re.split(r"(`[^`]*`)", teks):
        if not bagian:
            continue
        if len(bagian) > 1 and bagian.startswith("`") and bagian.endswith("`"):
            r = p.add_run(bagian[1:-1])
            r.font.name = MONO
            r.font.size = Pt(max(ukuran - 1.0, 7.5))
            r.font.color.rgb = RGBColor(0x2B, 0x2B, 0x2B)
            r.bold = tebal
            r.italic = miring
        else:
            r = p.add_run(bagian)
            r.font.size = Pt(ukuran)
            r.bold = tebal
            r.italic = miring
            if warna is not None:
                r.font.color.rgb = warna
    return p


def par_tengah(d, teks, ukuran, tebal=False, warna=None, after=2):
    p = d.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(after)
    tambah_inline(p, teks, ukuran=ukuran, tebal=tebal, warna=warna)
    return p


def garis(d):
    p = d.add_paragraph(style="Normal")
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(10)
    pPr = p._p.get_or_add_pPr()
    b = OxmlElement("w:pBdr")
    bawah = OxmlElement("w:bottom")
    bawah.set(qn("w:val"), "single")
    bawah.set(qn("w:sz"), "8")
    bawah.set(qn("w:space"), "1")
    bawah.set(qn("w:color"), "1F3864")
    b.append(bawah)
    sisip_pPr(pPr, b)


def paragraf(d, teks, ukuran=11, tebal=False, warna=None, after=5):
    p = d.add_paragraph(style="Normal")
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.keep_together = True
    tambah_inline(p, teks, ukuran=ukuran, tebal=tebal, warna=warna)
    return p


def kotak_narasi(d, teks):
    p = d.add_paragraph(style="Normal")
    pf = p.paragraph_format
    pf.left_indent = Cm(0.55)
    pf.right_indent = Cm(0.2)
    pf.space_before = Pt(2)
    pf.space_after = Pt(8)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.keep_together = True
    pPr = p._p.get_or_add_pPr()
    b = OxmlElement("w:pBdr")
    kiri = OxmlElement("w:left")
    kiri.set(qn("w:val"), "single")
    kiri.set(qn("w:sz"), "18")
    kiri.set(qn("w:space"), "6")
    kiri.set(qn("w:color"), "1F3864")
    b.append(kiri)
    sisip_pPr(pPr, b)
    s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear")
    s.set(qn("w:color"), "auto")
    s.set(qn("w:fill"), "EDF2F9")
    sisip_pPr(pPr, s)
    tambah_inline(p, teks, ukuran=10.5, miring=True, warna=TINTA)
    return p


def bulet(d, teks, ukuran=10.5):
    p = d.add_paragraph(style="Normal")
    pf = p.paragraph_format
    pf.left_indent = Cm(0.75)
    pf.first_line_indent = Cm(-0.4)
    pf.space_after = Pt(3)
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.keep_together = True
    r = p.add_run("•\t")
    r.font.size = Pt(ukuran)
    tambah_inline(p, teks, ukuran=ukuran)
    return p


def ceklis(d, teks, selesai, ukuran=10.5):
    p = d.add_paragraph(style="Normal")
    pf = p.paragraph_format
    pf.left_indent = Cm(0.75)
    pf.first_line_indent = Cm(-0.45)
    pf.space_after = Pt(3)
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.keep_together = True
    r = p.add_run(("☑" if selesai else "☐") + "\t")
    r.font.name = "DejaVu Sans"
    r.font.size = Pt(11)
    r.font.color.rgb = HIJAU if selesai else ABU
    tambah_inline(p, teks, ukuran=ukuran)
    return p


def tabel_isi(d, header, baris, lebar, ukuran=8.5):
    """Tabel bergaris dengan dukungan `kode` di dalam sel."""
    t = d.add_table(rows=1, cols=len(header))
    t.style = None
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for sisi in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{sisi}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "4")
        e.set(qn("w:space"), "0")
        e.set(qn("w:color"), "A6A6A6")
        b.append(e)
    tblPr.append(b)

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

    lay = OxmlElement("w:tblLayout")
    lay.set(qn("w:type"), "fixed")
    batas = tblPr.find(qn("w:tblBorders"))
    if batas is not None:
        batas.addnext(lay)
    else:
        tblPr.append(lay)

    for i, kol in enumerate(t._tbl.tblGrid.gridCol_lst):
        kol.set(qn("w:w"), str(int(lebar[i] * 567)))

    def isi_sel(c, teks, tebal=False):
        c.text = ""
        p = c.paragraphs[0]
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.0
        tambah_inline(p, str(teks), ukuran=ukuran, tebal=tebal)

    hdr = t.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    trPr.append(OxmlElement("w:cantSplit"))
    for i, teks in enumerate(header):
        c = hdr.cells[i]
        isi_sel(c, teks, tebal=True)
        dk.shd(c._tc, "D9E2F3")
        c.width = Cm(lebar[i])

    for isi in baris:
        row = t.add_row()
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for i, teks in enumerate(isi):
            c = row.cells[i]
            isi_sel(c, teks)
            c.width = Cm(lebar[i])

    return t


def baca_blok(path):
    baris = path.read_text(encoding="utf-8").splitlines()
    blok = []
    i = 0
    while i < len(baris):
        b = baris[i]
        if not b.strip():
            i += 1
            continue
        if b.startswith("|"):
            mentah = []
            while i < len(baris) and baris[i].startswith("|"):
                mentah.append(baris[i])
                i += 1
            blok.append(("tabel", mentah))
            continue
        if b.startswith("## "):
            blok.append(("h1", b[3:].strip()))
            i += 1
            continue
        if b.startswith("# "):
            blok.append(("judul", b[2:].strip()))
            i += 1
            continue
        if b.startswith(">"):
            isi = []
            while i < len(baris) and baris[i].startswith(">"):
                isi.append(baris[i].lstrip(">").strip())
                i += 1
            blok.append(("kutipan", " ".join(x for x in isi if x)))
            continue
        if b.startswith("- ["):
            selesai = b[3:4].lower() == "x"
            teks = b[6:].strip()
            i += 1
            while (
                i < len(baris)
                and baris[i].strip()
                and (baris[i].startswith("  ") or not re.match(r"^(#|>|\||- )", baris[i]))
            ):
                teks += " " + baris[i].strip()
                i += 1
            blok.append(("cek", teks, selesai))
            continue
        if b.startswith("- "):
            teks = b[2:].strip()
            i += 1
            while (
                i < len(baris)
                and baris[i].strip()
                and (baris[i].startswith("  ") or not re.match(r"^(#|>|\||- )", baris[i]))
            ):
                teks += " " + baris[i].strip()
                i += 1
            blok.append(("bulet", teks))
            continue
        isi = [b.strip()]
        i += 1
        while (
            i < len(baris)
            and baris[i].strip()
            and not re.match(r"^(#|>|\||- )", baris[i])
        ):
            isi.append(baris[i].strip())
            i += 1
        blok.append(("par", " ".join(isi)))
    return blok


def urai_tabel(mentah):
    def sel(b):
        return [x.strip() for x in b.strip().strip("|").split("|")]

    header = sel(mentah[0])
    isi = []
    for b in mentah[1:]:
        s = sel(b)
        if all(re.fullmatch(r":?-{3,}:?", x) for x in s):
            continue
        isi.append(s)
    return header, isi


def main():
    for alat in ("soffice", "ffprobe", "pdfinfo", "pdftotext"):
        if not shutil.which(alat):
            raise SystemExit(f"alat tidak ada: {alat}")
    if not TEMPLATE.exists():
        raise SystemExit(f"template tidak ada: {TEMPLATE}")
    if not SUMBER.exists():
        raise SystemExit(f"naskah tidak ada: {SUMBER}")

    dur, lebar_px, tinggi_px, fps = ukuran_video()
    assert 600 <= dur <= 720, dur
    assert (lebar_px, tinggi_px, fps) == (1920, 1080, 30), (lebar_px, tinggi_px, fps)
    mmss = f"{int(dur // 60)}:{dur % 60:04.1f}".replace(".", ",")

    d = docx.Document(str(TEMPLATE))
    dk.bersihkan(d)
    normal = d.styles["Normal"]
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.12
    normal.paragraph_format.space_after = Pt(5)

    d.core_properties.title = "Naskah Video TBP-2 — Gateway Tani, Kelompok 1"
    d.core_properties.subject = "Panduan dubbing video dasar TBP-2"
    d.core_properties.author = "Kelompok 1 — Sistem Operasi Kelas C"
    d.core_properties.comments = "Dirakit dari dokumen/naskah-video-tbp2.md"

    for bagian in d.sections:
        hp = bagian.header.paragraphs[0]
        hp.text = ""
        hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        r1 = hp.add_run("Naskah Video TBP-2 — Gateway Tani")
        r2 = hp.add_run("   ·   Kelompok 1 · Sistem Operasi")
        r2.italic = True
        for r in (r1, r2):
            r.font.size = Pt(8.5)
            r.font.color.rgb = RGBColor(0x7F, 0x7F, 0x7F)
    dk.nomor_halaman(d)

    blok = baca_blok(SUMBER)
    judul = next(b[1] for b in blok if b[0] == "judul")
    p = d.add_paragraph(style="Normal")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(judul)
    r.bold = True
    r.font.size = Pt(19)
    r.font.color.rgb = BIRU

    par_tengah(d, f"Panduan dubbing video dasar {mmss} · Sistem Operasi Kelas C",
               11.5, tebal=True, warna=ABU, after=2)
    par_tengah(d, "Kelompok 1 · 18 Desember 2026 · Program Studi S1 Informatika",
               9.5, warna=ABU, after=4)
    garis(d)

    ringkasan = [
        ("Dokumen", "Naskah dubbing video TBP-2, Kelompok 1"),
        ("Video acuan", "`dokumen/TBP-2_Video_Dasar_Kelompok1.mp4` — 32.927.965 B (31,4 MiB)"),
        ("Durasi dan format",
         f"{mmss} ({angka_id(dur)} detik), {lebar_px}x{tinggi_px}, "
         f"{fps} fps, H.264 Constrained Baseline + AAC senyap"),
        ("Isi video", "12 slide + 3 klip demo terminal full-frame `uas-gateway` (rekam ulang 19 Des 2026 23.54–23.58 WIB; `date` terminal 2026-12-19 vs data uji 18 Des 2026)"),
        ("Video final (bersuara)",
         "`dokumen/TBP-2_Video_Final_Kelompok1.mp4` — 10:58,3 (658,333 dtk), "
         "H.264 Constrained Baseline + AAC 48 kHz stereo, 42.811.762 B (40,8 MiB), "
         "+faststart, audio copy"),
        ("Intro",
         "`dokumen/TBP-2_Intro_Kelompok1.mp4` — 22,7 dtk (22,700; 681 frame), "
         "1920x1080 30 fps, H.264 + AAC 48 kHz stereo; dalam target 22–25 dtk"),
        ("Narasi",
         "`dokumen/TBP-2_Narasi_Kelompok1.wav` — 635,600 dtk, 48 kHz stereo, "
         "pcm_s16le, loudnorm I=-16:TP=-1.5:LRA=11"),
        ("Suara",
         "78 audio = 45 rekaman asli + 33 klon sintetis, 0 edge-tts. Audio: 20 rekaman "
         "asli Dendy + 9 klon Dendy (Cartesia), 25 rekaman asli Azkal + 4 klon Azkal, "
         "20 Sangga sintetis (clone Pocket TTS Indonesian, CC-BY-4.0). "
         "Asal-usul: dokumen/suara/SUMBER.md"),
        ("Anggaran intro",
         "Klip terpisah 22,7 dtk (target 22–25 dtk). Menyatu di Slide 1 tetap opsi."),
        ("Sudah selesai",
         "Video dasar 10:35,6 (32.927.965 B), video final 10:58,3 (42.811.762 B), intro, transkrip demo, dan naskah ini"),
        ("Diisi pemilik",
         "Video YouTube sudah diunggah 19 Des 2026; sisa unggah LMS dan rekaman asli yang belum lengkap"),
    ]
    tabel_isi(d, ["Keterangan", "Isi"], ringkasan, [4.2, 12.3])
    dk.caption(d, "Tabel 1. Keterangan dokumen naskah video.")

    lead = False
    for b in blok:
        jenis = b[0]
        if jenis == "judul":
            continue
        if jenis == "h1":
            teks = b[1]
            if teks.startswith("Segmen "):
                dk.h2(d, teks)
            else:
                dk.h1(d, teks)
            continue
        if jenis == "kutipan":
            kotak_narasi(d, b[1])
            continue
        if jenis == "bulet":
            bulet(d, b[1])
            continue
        if jenis == "cek":
            ceklis(d, b[1], b[2])
            continue
        if jenis == "tabel":
            header, isi = urai_tabel(b[1])
            if header[0].startswith("Waktu di video"):
                tabel_isi(d, header, isi, [4.6, 11.9])
                dk.caption(d, "Tabel 2. Peta waktu video dasar: posisi slide dan klip demo.")
            else:
                tabel_isi(d, header, isi, [2.3, 2.7, 2.6, 8.9])
                dk.caption(d, "Tabel 3. Pembagian segmen, pembicara, dan isi.")
            continue

        teks = b[1]
        if not lead:
            lead = True
            paragraf(d, teks, ukuran=10.5, warna=RGBColor(0x40, 0x40, 0x40), after=4)
        elif teks.startswith("Versi PDF:"):
            paragraf(d, teks, ukuran=9, warna=ABU, after=8)
        elif teks.endswith(":") and len(teks) < 60:
            paragraf(d, teks, ukuran=10.5, tebal=True, after=3)
        else:
            paragraf(d, teks)

    with tempfile.TemporaryDirectory(prefix="naskah-tbp2-") as tmp:
        tmp = Path(tmp)
        docx_path = tmp / "naskah-video-tbp2.docx"
        d.save(str(docx_path))
        profil = tmp / "lo"
        subprocess.run(
            [
                "soffice", "--headless",
                f"-env:UserInstallation=file://{profil}",
                "--convert-to", "pdf", "--outdir", str(KELUARAN.parent),
                str(docx_path),
            ],
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )

    if not KELUARAN.exists():
        raise SystemExit("PDF tidak terbentuk")

    info = subprocess.check_output(["pdfinfo", str(KELUARAN)], text=True)
    halaman = int(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1))
    teks_pdf = subprocess.check_output(["pdftotext", str(KELUARAN), "-"], text=True)
    wajib = (
        "Naskah Video TBP-2",
        "Cara pakai naskah ini",
        "Anggaran intro",
        "Intro tiga anggota",
        "tanpa klip wajah",
        "Tabel 2",
        "Tabel 3",
        "Segmen 9",
        "Daftar periksa sebelum unggah",
        "Video final (bersuara)",
        "10:58,3",
        "22,7 dtk",
        "Sangga sintetis",
        "45 rekaman asli",
        "33 klon sintetis",
        "0 edge-tts",
        mmss,
        angka_id(dur),
    )
    for potongan in wajib:
        if potongan not in teks_pdf:
            raise SystemExit(f"teks tidak ditemukan di PDF: {potongan}")

    ukuran_kb = KELUARAN.stat().st_size / 1024
    print(f"selesai: {KELUARAN} ({halaman} halaman, {ukuran_kb:.0f} KB)")


if __name__ == "__main__":
    main()
