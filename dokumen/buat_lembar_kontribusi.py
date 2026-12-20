#!/usr/bin/env python3
"""Merakit tiga lembar kontribusi & penilaian sejawat (Lampiran B) Kelompok 1.

Satu berkas DOCX untuk setiap anggota pengisi (R1, R2, R3). Kolom skor 1-5,
skor rata-rata, tanggal pengisian, catatan, dan tanda tangan sengaja
dibiarkan kosong untuk diisi manual oleh anggota; skrip ini tidak mengarang
penilaian.

Pemakaian:
    /home/dendy/Documents/Tugas/SO/.venv/bin/python dokumen/buat_lembar_kontribusi.py

Keluaran (satu halaman A4 per anggota):
    lembar-kontribusi/Lembar_Kontribusi_R1_Dendy.docx
    lembar-kontribusi/Lembar_Kontribusi_R2_Sangga.docx
    lembar-kontribusi/Lembar_Kontribusi_R3_Azkal.docx

Konversi PDF:
    soffice --headless --convert-to pdf --outdir lembar-kontribusi \
        lembar-kontribusi/Lembar_Kontribusi_R1_Dendy.docx \
        lembar-kontribusi/Lembar_Kontribusi_R2_Sangga.docx \
        lembar-kontribusi/Lembar_Kontribusi_R3_Azkal.docx
"""
from __future__ import annotations

from pathlib import Path

import docx
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

AKAR = Path(__file__).resolve().parent.parent
KELUARAN = AKAR / "lembar-kontribusi"

LEBAR_HALAMAN = 21.0
LEBAR_TEKS = 17.4  # A4 21 cm dikurangi margin kiri-kanan 2 x 1,8 cm
FONT = "Times New Roman"
BIRU = RGBColor(0x1F, 0x38, 0x64)
ABU = RGBColor(0x59, 0x59, 0x59)
HDR = "D9E2F3"
ISIAN = "FFF9E6"

# Urutan R1, R2, R3. Peran dan kontribusi utama dari data proyek (Lampiran 3
# laporan TBP-2 dan pembagian kerja README).
ANGGOTA = [
    {
        "kode": "R1",
        "nama": "Dendy Zainal Mutaqien",
        "nim": "250660121068",
        "peran": "Arsitek & Integrator",
        "kontribusi": (
            "Arsitektur dan integrasi lima container Docker Compose, batas "
            "sumber daya cgroup v2, koordinasi, dokumentasi, dan pengujian"
        ),
        "usulan": "60%",
        "berkas": "Lembar_Kontribusi_R1_Dendy",
    },
    {
        "kode": "R2",
        "nama": "R. Sangga Buana",
        "nim": "250660121021",
        "peran": "Penyimpanan & Pemulihan; Kinerja & Memori",
        "kontribusi": (
            "Volume dan persistensi data, backup/restore (RTO/RPO), "
            "pengukuran kinerja dan memori"
        ),
        "usulan": "20%",
        "berkas": "Lembar_Kontribusi_R2_Sangga",
    },
    {
        "kode": "R3",
        "nama": "M. Azkal Azkiya",
        "nim": "250660121107",
        "peran": "Keamanan",
        "kontribusi": (
            "Audit I-7, hardening VM dan broker MQTT (TLS 8883, autentikasi, "
            "ACL), serta verifikasi akses"
        ),
        "usulan": "20%",
        "berkas": "Lembar_Kontribusi_R3_Azkal",
    },
]

KOLOM_UTAMA = [
    "Nama anggota",
    "Peran",
    "Kontribusi utama",
    "Kehadiran & komunikasi",
    "Kualitas kerja",
    "Ketepatan waktu",
    "Skor rata-rata",
]
LEBAR_UTAMA = [2.9, 2.6, 4.4, 2.0, 1.75, 1.75, 2.0]  # total 17,4 cm
KOLOM_SKOR = {3, 4, 5, 6}


# ------------------------------------------------------------ util OOXML

def atur_font(run, ukuran=None, tebal=False, miring=False, warna=None):
    run.bold = tebal
    run.italic = miring
    if ukuran:
        run.font.size = Pt(ukuran)
    if warna is not None:
        run.font.color.rgb = warna
    run.font.name = FONT
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for atribut in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(atribut), FONT)


def tulis_par(par, teks, ukuran=9, tebal=False, miring=False, warna=None,
              rata="left", sebelum=0, sesudah=0):
    par.alignment = {
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
        "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
    }[rata]
    pf = par.paragraph_format
    pf.space_before = Pt(sebelum)
    pf.space_after = Pt(sesudah)
    pf.line_spacing = 1.0
    run = par.add_run(teks)
    atur_font(run, ukuran, tebal, miring, warna)
    return par


def arsir(sel, warna):
    tc_pr = sel._tc.get_or_add_tcPr()
    for lama in tc_pr.findall(qn("w:shd")):
        tc_pr.remove(lama)
    s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear")
    s.set(qn("w:color"), "auto")
    s.set(qn("w:fill"), warna)
    tc_pr.append(s)


def siapkan_tabel(d, baris, kolom, lebar, border=True, warna_border="8EA9DB"):
    t = d.add_table(rows=baris, cols=kolom)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tbl_pr = t._tbl.tblPr
    for lama in tbl_pr.findall(qn("w:tblW")):
        tbl_pr.remove(lama)
    for lama in tbl_pr.findall(qn("w:tblLayout")):
        tbl_pr.remove(lama)
    tw = OxmlElement("w:tblW")
    tw.set(qn("w:w"), str(int(round(sum(lebar) * 567))))
    tw.set(qn("w:type"), "dxa")
    tbl_pr.append(tw)

    borders = OxmlElement("w:tblBorders")
    for sisi in ("top", "left", "bottom", "right", "insideH", "insideV"):
        e = OxmlElement(f"w:{sisi}")
        if border:
            e.set(qn("w:val"), "single")
            e.set(qn("w:sz"), "6")
            e.set(qn("w:space"), "0")
            e.set(qn("w:color"), warna_border)
        else:
            e.set(qn("w:val"), "nil")
        borders.append(e)
    tbl_pr.append(borders)

    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)

    mar = OxmlElement("w:tblCellMar")
    for sisi, nilai in (("top", 60), ("left", 90), ("bottom", 60), ("right", 90)):
        e = OxmlElement(f"w:{sisi}")
        e.set(qn("w:w"), str(nilai))
        e.set(qn("w:type"), "dxa")
        mar.append(e)
    tbl_pr.append(mar)

    for i, kol in enumerate(t._tbl.tblGrid.gridCol_lst):
        kol.set(qn("w:w"), str(int(round(lebar[i] * 567))))
    for row in t.rows:
        for i, sel in enumerate(row.cells):
            sel.width = Cm(lebar[i])
    return t


def tinggi_baris(row, cm):
    tr_pr = row._tr.get_or_add_trPr()
    h = OxmlElement("w:trHeight")
    h.set(qn("w:val"), str(int(round(cm * 567))))
    h.set(qn("w:hRule"), "atLeast")
    tr_pr.append(h)


def jangan_pecah(row, ulang_header=False):
    tr_pr = row._tr.get_or_add_trPr()
    tr_pr.append(OxmlElement("w:cantSplit"))
    if ulang_header:
        tr_pr.append(OxmlElement("w:tblHeader"))


def sel_kosong(sel):
    sel.text = ""
    par = sel.paragraphs[0]
    par.paragraph_format.space_before = Pt(0)
    par.paragraph_format.space_after = Pt(0)


# ------------------------------------------------------------ bagian lembar

def judul(d):
    p = d.add_paragraph()
    tulis_par(p, "LEMBAR KONTRIBUSI & PENILAIAN SEJAWAT", 15, tebal=True,
              warna=BIRU, rata="center", sesudah=1)
    p2 = d.add_paragraph()
    tulis_par(
        p2,
        "Lampiran B · Proyek UAS Sistem Operasi (USA-WP2260110) · Kelas C · "
        "Kelompok 1 — Gateway Tani",
        9, warna=ABU, rata="center", sesudah=6,
    )


def kotak_instruksi(d):
    t = siapkan_tabel(d, 1, 1, [LEBAR_TEKS], border=True, warna_border="8EA9DB")
    sel = t.rows[0].cells[0]
    arsir(sel, "EAF1FB")
    sel_kosong(sel)
    tulis_par(
        sel.paragraphs[0],
        "Diisi oleh setiap anggota secara terpisah; skor penilaian sejawat 1–5 "
        "untuk setiap anggota termasuk diri sendiri.",
        9.5, tebal=True, warna=BIRU, rata="center", sebelum=1, sesudah=1,
    )
    return t


def tabel_identitas(d, pengisi):
    lebar = [2.6, 6.2, 3.0, 5.6]
    t = siapkan_tabel(d, 2, 4, lebar)
    isi = [
        ("Nama pengisi", f"{pengisi['nama']} ({pengisi['kode']})", "NIM", pengisi["nim"]),
        ("Peran", pengisi["peran"], "Tanggal pengisian", ""),
    ]
    for r, baris in enumerate(isi):
        row = t.rows[r]
        tinggi_baris(row, 0.62)
        jangan_pecah(row)
        for c, teks in enumerate(baris):
            sel = row.cells[c]
            sel_kosong(sel)
            label = (c % 2 == 0)
            if label:
                arsir(sel, HDR)
                tulis_par(sel.paragraphs[0], teks, 9, tebal=True, warna=BIRU,
                          sebelum=1, sesudah=1)
            else:
                tulis_par(sel.paragraphs[0], teks, 9.5, sebelum=1, sesudah=1)
    return t


def tabel_penilaian(d):
    t = siapkan_tabel(d, 1 + len(ANGGOTA), len(KOLOM_UTAMA), LEBAR_UTAMA)
    hdr = t.rows[0]
    jangan_pecah(hdr, ulang_header=True)
    tinggi_baris(hdr, 1.0)
    for i, teks in enumerate(KOLOM_UTAMA):
        sel = hdr.cells[i]
        sel_kosong(sel)
        arsir(sel, HDR)
        tulis_par(sel.paragraphs[0], teks, 8.5, tebal=True, warna=BIRU,
                  rata="center", sebelum=1, sesudah=1)
        sel.vertical_alignment = 1  # center

    for r, a in enumerate(ANGGOTA, start=1):
        row = t.rows[r]
        jangan_pecah(row)
        tinggi_baris(row, 1.7)
        for c in range(len(KOLOM_UTAMA)):
            sel = row.cells[c]
            sel_kosong(sel)
            sel.vertical_alignment = 1
            par = sel.paragraphs[0]
            if c == 0:
                tulis_par(par, f"{a['kode']} · {a['nama']}", 8.5, tebal=True,
                          sebelum=1, sesudah=0)
                p2 = sel.add_paragraph()
                tulis_par(p2, f"NIM {a['nim']}", 8, warna=ABU, sebelum=0, sesudah=1)
            elif c == 1:
                tulis_par(par, a["peran"], 8.5, sebelum=1, sesudah=1)
            elif c == 2:
                tulis_par(par, a["kontribusi"], 8.5, sebelum=1, sesudah=1)
            else:
                arsir(sel, ISIAN)
    return t


def keterangan(d, pengisi):
    p = d.add_paragraph()
    tulis_par(
        p,
        "Keterangan skor: 1 = sangat kurang · 2 = kurang · 3 = cukup · "
        "4 = baik · 5 = sangat baik.",
        8.5, sebelum=5, sesudah=1,
    )
    p2 = d.add_paragraph()
    tulis_par(
        p2,
        "Skor rata-rata = (Kehadiran & komunikasi + Kualitas kerja + "
        "Ketepatan waktu) ÷ 3. Tuliskan angka 1–5 pada kolom skor untuk "
        "setiap anggota, termasuk diri sendiri.",
        8.5, sebelum=0, sesudah=2,
    )
    p3 = d.add_paragraph()
    tulis_par(
        p3,
        f"Catatan untuk anggota lain (opsional):",
        8.5, tebal=True, sebelum=3, sesudah=1,
    )
    for _ in range(2):
        pk = d.add_paragraph()
        tulis_par(pk, "_" * 112, 8.5, warna=ABU, sebelum=0, sesudah=0)
    p4 = d.add_paragraph()
    usulan = " · ".join(f"{a['kode']} {a['usulan']}" for a in ANGGOTA)
    tulis_par(
        p4,
        f"Usulan persentase kontribusi awal ({usulan}) adalah usulan ketua "
        "kelompok, bukan skor sejawat. Skor penilaian sejawat di lembar ini "
        "yang dipakai untuk faktor kontribusi (0,8–1,1).",
        8, miring=True, warna=ABU, sebelum=4, sesudah=4,
    )


def tanda_tangan(d, pengisi):
    lebar = [6.4, 5.5, 5.5]
    t = siapkan_tabel(d, 3, 3, lebar, border=False)
    tinggi_baris(t.rows[0], 0.45)
    tinggi_baris(t.rows[1], 2.0)
    tinggi_baris(t.rows[2], 0.45)
    baris0 = ["Pengisi,", "Tanda tangan,", "Tanggal,"]
    baris2 = [f"({pengisi['nama']} — {pengisi['kode']})", "", ""]
    for r, isi in enumerate((baris0, ["", "", ""], baris2)):
        for c, teks in enumerate(isi):
            sel = t.rows[r].cells[c]
            sel_kosong(sel)
            if teks:
                tulis_par(sel.paragraphs[0], teks, 9, sebelum=0, sesudah=0,
                          tebal=(r == 2 and c == 0))
    return t


def footer(seksi):
    ft = seksi.footer
    p = ft.paragraphs[0]
    tulis_par(
        p,
        "Kelompok 1 — Gateway Tani · Lembar Kontribusi & Penilaian Sejawat "
        "(Lampiran B) · skor dan tanda tangan diisi manual",
        7.5, warna=ABU, rata="center", sebelum=0, sesudah=0,
    )


def buat_lembar(pengisi):
    d = docx.Document()
    seksi = d.sections[0]
    seksi.page_width = Cm(LEBAR_HALAMAN)
    seksi.page_height = Cm(29.7)
    seksi.top_margin = Cm(1.5)
    seksi.bottom_margin = Cm(1.4)
    seksi.left_margin = Cm(1.8)
    seksi.right_margin = Cm(1.8)
    seksi.header_distance = Cm(0.8)
    seksi.footer_distance = Cm(0.7)

    normal = d.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(9.5)
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for atribut in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(atribut), FONT)
    normal.paragraph_format.space_after = Pt(0)
    normal.paragraph_format.line_spacing = 1.0

    judul(d)
    kotak_instruksi(d)
    sp = d.add_paragraph()
    sp.paragraph_format.space_after = Pt(2)
    tabel_identitas(d, pengisi)
    sp2 = d.add_paragraph()
    sp2.paragraph_format.space_after = Pt(2)
    tabel_penilaian(d)
    keterangan(d, pengisi)
    tanda_tangan(d, pengisi)
    footer(seksi)
    return d


def main():
    KELUARAN.mkdir(parents=True, exist_ok=True)
    for a in ANGGOTA:
        d = buat_lembar(a)
        tujuan = KELUARAN / f"{a['berkas']}.docx"
        d.save(str(tujuan))
        print(f"ditulis: {tujuan.relative_to(AKAR)}")


if __name__ == "__main__":
    main()
