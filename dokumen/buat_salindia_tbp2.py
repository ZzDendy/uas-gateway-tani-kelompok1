#!/usr/bin/env python3
"""Salindia presentasi TBP-2 (12 slide) untuk Gateway Tani Kelompok 1.

Angka diambil dari bukti-tbp2/ringkasan-kinerja.json dan laporan TBP-2.
Jalankan dengan /tmp/pptx-venv/bin/python, lalu ekspor PDF lewat soffice.
"""
import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
GAMBAR = ROOT / "dokumen" / "gambar-tbp2"
KELUAR = ROOT / "dokumen" / "TBP-2_Presentasi_Kelompok1.pptx"
KINERJA = json.loads((ROOT / "bukti-tbp2" / "ringkasan-kinerja.json").read_text())

INK = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x47, 0x55, 0x69)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_MUDA = RGBColor(0xF0, 0xFD, 0xFA)
AMBER = RGBColor(0xB4, 0x53, 0x09)
KARTU = RGBColor(0xF8, 0xFA, 0xFC)
GARIS = RGBColor(0xE2, 0xE8, 0xF0)
PUTIH = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "Inter"
MONO = "DejaVu Sans Mono"
LEBAR, TINGGI = Inches(13.333), Inches(7.5)
KIRI, LEBAR_ISI = Inches(0.9), Inches(11.53)


def koma(nilai, digit=1):
    return f"{nilai:,.{digit}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def teks(slide, x, y, w, h, isi, ukuran=16, tebal=False, warna=INK, rata=PP_ALIGN.LEFT,
         font=FONT, spasi=6, jangkar=MSO_ANCHOR.TOP):
    """Kotak teks satu paragraf; isi boleh berupa daftar baris."""
    kotak = slide.shapes.add_textbox(x, y, w, h)
    tf = kotak.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = jangkar
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    baris = isi if isinstance(isi, (list, tuple)) else [isi]
    for i, b in enumerate(baris):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = rata
        p.space_after = Pt(spasi)
        r = p.add_run()
        r.text = b
        r.font.name = font
        r.font.size = Pt(ukuran)
        r.font.bold = tebal
        r.font.color.rgb = warna
    return kotak


def butir(slide, x, y, w, h, isi, ukuran=16, spasi=12):
    """Daftar butir dengan penanda garis pendek."""
    kotak = slide.shapes.add_textbox(x, y, w, h)
    tf = kotak.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, b in enumerate(isi):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(spasi)
        penanda = p.add_run()
        penanda.text = "\u2014  "
        penanda.font.name = FONT
        penanda.font.size = Pt(ukuran)
        penanda.font.color.rgb = TEAL
        penanda.font.bold = True
        r = p.add_run()
        r.text = b
        r.font.name = FONT
        r.font.size = Pt(ukuran)
        r.font.color.rgb = INK
    return kotak


def kartu(slide, x, y, w, h, warna_kartu=KARTU, warna_tepi=GARIS):
    bentuk = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    bentuk.adjustments[0] = 0.06
    bentuk.fill.solid()
    bentuk.fill.fore_color.rgb = warna_kartu
    bentuk.line.color.rgb = warna_tepi
    bentuk.line.width = Pt(1)
    bentuk.shadow.inherit = False
    return bentuk


def angka_besar(slide, x, y, w, nilai, label, warna=TEAL):
    teks(slide, x, y, w, Inches(0.7), nilai, ukuran=36, tebal=True, warna=warna)
    teks(slide, x, y + Inches(0.72), w, Inches(0.8), label, ukuran=12, warna=MUTED)


def kerangka(prs, judul, pembicara, nomor):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    teks(slide, KIRI, Inches(0.5), LEBAR_ISI, Inches(0.6), judul, ukuran=30, tebal=True)
    garis = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, KIRI, Inches(1.16), Inches(1.1), Pt(3))
    garis.fill.solid()
    garis.fill.fore_color.rgb = TEAL
    garis.line.fill.background()
    teks(slide, KIRI + LEBAR_ISI - Inches(3.2), Inches(0.58), Inches(3.2), Inches(0.4),
         pembicara, ukuran=12, warna=TEAL, tebal=True, rata=PP_ALIGN.RIGHT)
    teks(slide, KIRI, Inches(7.02), Inches(8), Inches(0.3),
         "Gateway Tani \u00b7 Kelompok 1 \u00b7 TBP-2 Sistem Operasi", ukuran=10, warna=MUTED)
    teks(slide, KIRI + LEBAR_ISI - Inches(2), Inches(7.02), Inches(2), Inches(0.3),
         f"{nomor} / 12", ukuran=10, warna=MUTED, rata=PP_ALIGN.RIGHT)
    return slide


def gambar(slide, path, x, y, w, h):
    """Sisipkan gambar dengan rasio asli di dalam kotak w x h, rata tengah."""
    from PIL import Image
    with Image.open(path) as im:
        rasio = im.size[0] / im.size[1]
    lebar = w
    tinggi = Emu(int(lebar / rasio))
    if tinggi > h:
        tinggi = h
        lebar = Emu(int(tinggi * rasio))
    slide.shapes.add_picture(str(path), Emu(int(x + (w - lebar) / 2)), Emu(int(y + (h - tinggi) / 2)),
                             lebar, tinggi)


def slide_judul(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    pita = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.28), TINGGI)
    pita.fill.solid()
    pita.fill.fore_color.rgb = TEAL
    pita.line.fill.background()
    teks(s, KIRI, Inches(0.85), Inches(9), Inches(0.4),
         "TUGAS BESAR PROYEK 2 \u00b7 SISTEM OPERASI \u00b7 KELAS C", ukuran=13, tebal=True, warna=TEAL)
    teks(s, KIRI, Inches(1.35), Inches(10.5), Inches(1.2), "Gateway Tani", ukuran=54, tebal=True)
    teks(s, KIRI, Inches(2.5), Inches(9.6), Inches(1.0),
         "Prototipe, pengujian, dan hardening gateway IoT pertanian berbasis Linux", ukuran=20,
         warna=MUTED)
    teks(s, KIRI, Inches(4.1), Inches(6), Inches(0.4), "KELOMPOK 1", ukuran=12, tebal=True, warna=MUTED)
    anggota = [
        "Dendy Zainal Mutaqien \u2014 R1 Arsitek & Integrator",
        "R. Sangga Buana \u2014 R2 Penyimpanan & Pemulihan",
        "M. Azkal Azkiya \u2014 R3 Keamanan",
    ]
    teks(s, KIRI, Inches(4.5), Inches(7.4), Inches(1.5), anggota, ukuran=14, spasi=9)
    kartu(s, Inches(8.4), Inches(4.1), Inches(4.0), Inches(1.55), TEAL_MUDA, TEAL)
    teks(s, Inches(8.7), Inches(4.35), Inches(3.5), Inches(0.4),
         "LINGKUNGAN UJI", ukuran=10, tebal=True, warna=TEAL)
    teks(s, Inches(8.7), Inches(4.7), Inches(3.5), Inches(0.9),
         ["VM uas-gateway", "Debian 12 \u00b7 2 vCPU \u00b7 972 MiB", "18 Desember 2026"],
         ukuran=13, spasi=3)
    teks(s, KIRI, Inches(6.75), Inches(11.5), Inches(0.3),
         "Materi dirakit dari dokumen TBP-2 dan transkrip bukti di bukti-tbp2/.", ukuran=10, warna=MUTED)


def slide_masalah(prs):
    s = kerangka(prs, "Masalah dan tujuan pengujian", "R1 \u00b7 Dendy", 2)
    teks(s, KIRI, Inches(1.55), Inches(5.4), Inches(0.4), "MASALAH", ukuran=11, tebal=True, warna=MUTED)
    butir(s, KIRI, Inches(1.95), Inches(5.4), Inches(3.6), [
        "Gateway menulis ke disk terlalu besar, kartu SD edge cepat habis.",
        "Batas memori ketat: 972 MiB, tanpa swap.",
        "Broker MQTT terbuka tanpa TLS dan autentikasi.",
        "Data harus selamat saat container dibuat ulang dan saat basis data rusak.",
        "Temuan keamanan I-7 belum ditutup.",
    ], ukuran=15, spasi=13)
    teks(s, Inches(6.9), Inches(1.55), Inches(5.4), Inches(0.4), "METRIK KEBERHASILAN", ukuran=11,
         tebal=True, warna=MUTED)
    baris = [
        ("Loss pesan", "0% pada kedua kondisi"),
        ("Tulis disk", "turun terhadap baseline"),
        ("RTO / RPO", "\u2264 15 menit / \u2264 1 jam"),
        ("Persistensi", "0 baris hilang"),
        ("Hardening I-7", "\u2265 5 temuan dimitigasi"),
    ]
    for i, (k, v) in enumerate(baris):
        y = Inches(1.95 + i * 0.68)
        kartu(s, Inches(6.9), y, Inches(5.4), Inches(0.56))
        teks(s, Inches(7.1), y + Inches(0.15), Inches(2.0), Inches(0.3), k, ukuran=13, tebal=True)
        teks(s, Inches(9.1), y + Inches(0.15), Inches(3.0), Inches(0.3), v, ukuran=13, warna=MUTED)
    teks(s, KIRI, Inches(6.0), LEBAR_ISI, Inches(0.6),
         "Pertanyaan riset: seberapa jauh optimasi menurunkan tulis disk tanpa mengorbankan throughput, "
         "dan apakah sistem pulih serta mempertahankan data?", ukuran=14, warna=TEAL)


def slide_arsitektur(prs):
    s = kerangka(prs, "Arsitektur final lima container", "R1 \u00b7 Dendy", 3)
    gambar(s, GAMBAR / "arsitektur-tbp2.png", KIRI, Inches(1.45), Inches(8.0), Inches(5.3))
    butir(s, Inches(9.15), Inches(1.7), Inches(3.3), Inches(4.8), [
        "Sensor ke broker TLS 8883 dengan kredensial dan ACL.",
        "Logger menulis batch ke SQLite WAL di volume.",
        "Dashboard nginx dengan basic auth.",
        "read-only rootfs, cap_drop ALL, no-new-privileges.",
        "Hanya dashboard yang terbuka ke host.",
    ], ukuran=13, spasi=12)


def slide_metode(prs):
    s = kerangka(prs, "Metode pengujian", "R1 \u00b7 Dendy", 4)
    kolom = [
        ("BEBAN", ["50 node virtual", "1 pesan/detik/node", "Durasi 60 detik", "3 ulangan tiap kondisi"]),
        ("BASELINE", ["MQTT 1883 polos", "Tanpa TLS", "Tanpa autentikasi", "Tanpa batch"]),
        ("OPTIMASI", ["MQTT TLS 8883", "Autentikasi + ACL", "Batch 25 / 1000 ms", "WAL + batas log"]),
    ]
    for i, (judul, isi) in enumerate(kolom):
        x = Inches(0.9 + i * 3.9)
        kartu(s, x, Inches(1.6), Inches(3.6), Inches(2.5))
        teks(s, x + Inches(0.25), Inches(1.8), Inches(3.1), Inches(0.3), judul, ukuran=11, tebal=True,
             warna=TEAL)
        teks(s, x + Inches(0.25), Inches(2.25), Inches(3.1), Inches(1.6), isi, ukuran=14, spasi=6)
    teks(s, KIRI, Inches(4.4), LEBAR_ISI, Inches(0.4), "PENGUKURAN", ukuran=11, tebal=True, warna=MUTED)
    butir(s, KIRI, Inches(4.8), Inches(11.2), Inches(1.8), [
        "Kinerja: /proc/diskstats, docker stats, metrik API, delta baris basis data.",
        "Memori: cgroup v2 memory.peak, memory.swap.current, oom_kill; swap VM.",
        "Pemulihan dan persistensi: trial backup\u2013rusak\u2013restore dengan SHA-256, lalu compose down/up.",
        "Keamanan: audit sebelum/sesudah dan uji akses anonim, TLS, serta dashboard.",
    ], ukuran=14, spasi=8)
    teks(s, KIRI, Inches(6.55), LEBAR_ISI, Inches(0.4),
         "Catatan validitas: baseline dan optimasi berbeda lebih dari satu variabel, sehingga selisih "
         "dibahas sebagai gabungan perubahan.", ukuran=12, warna=AMBER)


def slide_kinerja(prs):
    b, o = KINERJA["baseline"], KINERJA["optimasi"]
    s = kerangka(prs, "Kinerja: throughput stabil, tulis disk turun", "R2 \u00b7 Sangga", 5)
    gambar(s, GAMBAR / "kinerja-tbp2.png", KIRI, Inches(1.45), Inches(8.3), Inches(3.1))
    angka_besar(s, Inches(9.5), Inches(1.55), Inches(3.2), "\u2212" + koma((b["avg_disk_mib_jam"] - o["avg_disk_mib_jam"]) / b["avg_disk_mib_jam"] * 100) + "%",
                "tulis disk per jendela uji")
    angka_besar(s, Inches(9.5), Inches(3.15), Inches(3.2), koma(o["avg_throughput_msg_s"], 2), "pesan/detik (optimasi)", warna=INK)
    teks(s, KIRI, Inches(4.85), LEBAR_ISI, Inches(1.9), [
        f"Latensi rata-rata turun dari {koma(b['avg_lat_mean']*1000)} ms ke {koma(o['avg_lat_mean']*1000)} ms. Ekor 342 ms pada baseline hilang.",
        f"Median hampir sama ({koma(b['avg_lat_median']*1000)} \u2192 {koma(o['avg_lat_median']*1000)} ms), jadi optimasi lebih banyak mengurangi variasi daripada mempercepat tiap request.",
        f"Loss 0% dan {b['avg_gagal_delta']:.0f} kegagalan sensor pada kedua kondisi. Throughput dibatasi beban 50 pesan/detik yang ditawarkan.",
    ], ukuran=14, spasi=9)


def slide_memori(prs):
    s = kerangka(prs, "Memori: puncak cgroup jauh di bawah batas", "R2 \u00b7 Sangga", 6)
    data = [
        ("tani-api", "53,90", "128", "42,1%"),
        ("tani-logger", "31,45", "64", "49,1%"),
        ("tani-sensor", "30,57", "64", "47,8%"),
        ("tani-broker", "20,12", "64", "31,4%"),
        ("tani-dashboard", "14,92", "64", "23,3%"),
    ]
    teks(s, KIRI, Inches(1.6), Inches(5.5), Inches(0.3), "CONTAINER", ukuran=10, tebal=True, warna=MUTED)
    teks(s, Inches(3.3), Inches(1.6), Inches(1.2), Inches(0.3), "PEAK", ukuran=10, tebal=True, warna=MUTED)
    teks(s, Inches(4.5), Inches(1.6), Inches(1.2), Inches(0.3), "BATAS", ukuran=10, tebal=True, warna=MUTED)
    teks(s, Inches(5.7), Inches(1.6), Inches(1.2), Inches(0.3), "PAKAI", ukuran=10, tebal=True, warna=MUTED)
    for i, (nama, puncak, batas, pakai) in enumerate(data):
        y = Inches(2.0 + i * 0.62)
        if i % 2 == 0:
            kartu(s, KIRI - Inches(0.08), y - Inches(0.06), Inches(6.3), Inches(0.5), KARTU, KARTU)
        teks(s, KIRI, y, Inches(2.3), Inches(0.3), nama, ukuran=14, font=MONO)
        teks(s, Inches(3.3), y, Inches(1.2), Inches(0.3), puncak, ukuran=14, tebal=True)
        teks(s, Inches(4.5), y, Inches(1.2), Inches(0.3), batas, ukuran=14, warna=MUTED)
        teks(s, Inches(5.7), y, Inches(1.2), Inches(0.3), pakai, ukuran=14, warna=TEAL)
    teks(s, KIRI, Inches(5.2), Inches(6.2), Inches(0.3), "Satuan MiB. Total 150,96 dari 384 MiB (39,3%).", ukuran=11, warna=MUTED)
    kartu(s, Inches(7.4), Inches(1.6), Inches(5.0), Inches(2.1), TEAL_MUDA, TEAL)
    teks(s, Inches(7.7), Inches(1.85), Inches(4.4), Inches(0.3), "TIDAK ADA TEKANAN MEMORI", ukuran=11, tebal=True, warna=TEAL)
    teks(s, Inches(7.7), Inches(2.25), Inches(4.4), Inches(1.2),
         ["memory.swap.current = 0", "oom_kill = 0", "Swap VM = 0"], ukuran=15, spasi=5, font=MONO)
    teks(s, Inches(7.4), Inches(4.0), Inches(5.0), Inches(2.4), [
        "free -m: 972 MiB total, 485 MiB used, 529 MiB buff/cache, 487 MiB available.",
        "Semua container berada di bawah memory.max. API memakai bagian terbesar karena proses Python dan SQLite.",
        "Tanpa swap, batas 972 MiB tetap sempit. Pengujian ini belum membuktikan perilaku di bawah beban lebih besar.",
    ], ukuran=13, spasi=10)


def slide_log(prs):
    s = kerangka(prs, "Log dan disk: pemborosan terbesar teratasi", "R2 \u00b7 Sangga", 7)
    angka_besar(s, KIRI, Inches(1.55), Inches(3.4), "22,60 \u2192 2,63", "GiB per jam tulis disk")
    angka_besar(s, Inches(4.6), Inches(1.55), Inches(3.4), "\u221288,4%", "selisih baseline ke optimasi")
    butir(s, KIRI, Inches(3.3), Inches(6.6), Inches(2.8), [
        "json-file dibatasi max-size 1m dan max-file 1 untuk setiap layanan.",
        "Access log nginx dimatikan, header versi belum disembunyikan.",
        "Log API dan logger ditulis ke tmpfs /tmp/tani dengan rotasi 256 KiB \u00d7 2.",
        "SQLite WAL dan synchronous=1 mengurangi fsync tanpa kehilangan data.",
    ], ukuran=14, spasi=10)
    kartu(s, Inches(7.6), Inches(3.3), Inches(4.8), Inches(2.6))
    teks(s, Inches(7.9), Inches(3.5), Inches(4.3), Inches(0.3), "UKURAN SAAT SNAPSHOT", ukuran=10, tebal=True, warna=MUTED)
    teks(s, Inches(7.9), Inches(3.9), Inches(4.3), Inches(1.8), [
        "broker    157.328 B",
        "api.log     48.229 B",
        "dashboard   1.446 B",
        "sensor        908 B",
        "logger.log      0 B",
    ], ukuran=13, font=MONO, spasi=5)


def slide_pemulihan(prs):
    s = kerangka(prs, "Pemulihan: RTO 18 detik, RPO 43 detik", "R2 \u00b7 Sangga", 8)
    angka_besar(s, KIRI, Inches(1.55), Inches(3.2), "43,0 s", "RPO rata-rata 3 trial")
    angka_besar(s, Inches(4.4), Inches(1.55), Inches(3.2), "18,3 s", "RTO rata-rata 3 trial")
    butir(s, KIRI, Inches(3.3), Inches(6.8), Inches(2.6), [
        "Trial: backup online, tulis 30 detik, timpa 4096 byte pertama tani.db, hapus -wal/-shm, restore.",
        "Jumlah baris dan SHA-256 backup sama dengan basis data hasil restore.",
        "Dashboard merespons HTTP 200 setelah pemulihan, lalu 36 baris baru masuk.",
        "RPO terukur mengikuti jendela backup 30 detik pada percobaan, bukan interval backup produksi.",
    ], ukuran=14, spasi=10)
    kartu(s, Inches(7.8), Inches(3.3), Inches(4.6), Inches(2.2), TEAL_MUDA, TEAL)
    teks(s, Inches(8.1), Inches(3.5), Inches(4.0), Inches(0.3), "TARGET TERPENUHI", ukuran=10, tebal=True, warna=TEAL)
    teks(s, Inches(8.1), Inches(3.9), Inches(4.0), Inches(1.4), [
        "RTO \u2264 15 menit", "RPO \u2264 1 jam", "Data utuh (SHA cocok)"], ukuran=14, spasi=6)
    teks(s, KIRI, Inches(6.0), LEBAR_ISI, Inches(0.4),
         "Skenario yang diuji adalah kerusakan logis basis data, bukan kehilangan seluruh disk atau kegagalan host.",
         ukuran=12, warna=MUTED)


def slide_persistensi(prs):
    s = kerangka(prs, "Persistensi: tidak ada baris yang hilang", "R3 \u00b7 Azkal", 9)
    baris = [
        ("Jumlah baris", "55.593", "55.593", "selisih 0"),
        ("Volume", "4", "4", "tani-data, tani-backup, broker-data, broker-log"),
        ("Dashboard tanpa kredensial", "\u2014", "401", "akses ditolak"),
        ("Dashboard dengan kredensial", "\u2014", "200", "akses diterima"),
        ("Mode SQLite", "\u2014", "WAL, synchronous=1", "WAL tetap aktif"),
    ]
    for i, (periksa, sebelum, sesudah, catatan) in enumerate(baris):
        y = Inches(1.7 + i * 0.85)
        kartu(s, KIRI, y, LEBAR_ISI, Inches(0.72), KARTU if i % 2 == 0 else PUTIH, GARIS)
        teks(s, KIRI + Inches(0.15), y + Inches(0.2), Inches(3.6), Inches(0.3), periksa, ukuran=13, tebal=True)
        teks(s, Inches(4.3), y + Inches(0.2), Inches(1.6), Inches(0.3), sebelum, ukuran=13, warna=MUTED)
        teks(s, Inches(5.9), y + Inches(0.2), Inches(2.2), Inches(0.3), sesudah, ukuran=13, tebal=True)
        teks(s, Inches(8.2), y + Inches(0.2), Inches(3.9), Inches(0.3), catatan, ukuran=12, warna=MUTED)
    teks(s, KIRI, Inches(6.1), LEBAR_ISI, Inches(0.6),
         "Uji memakai docker compose down tanpa -v lalu up. Sensor membuka 12 koneksi TLS setelah restart dan buffer logger berisi 7 pesan.",
         ukuran=12, warna=MUTED)


def slide_hardening(prs):
    s = kerangka(prs, "Hardening I-7: lima tuntas, sisanya jujur dicatat", "R3 \u00b7 Azkal", 10)
    angka_besar(s, KIRI, Inches(1.55), Inches(2.4), "5", "temuan tuntas")
    angka_besar(s, Inches(3.4), Inches(1.55), Inches(2.4), "2", "sebagian", warna=AMBER)
    angka_besar(s, Inches(5.9), Inches(1.55), Inches(2.4), "1", "belum ditutup", warna=AMBER)
    angka_besar(s, Inches(8.4), Inches(1.55), Inches(3.4), "1", "tidak dapat di VM", warna=MUTED)
    butir(s, KIRI, Inches(3.3), Inches(6.6), Inches(2.8), [
        "F-01 MQTT anonim: ditolak setelah TLS dan ACL.",
        "F-03 SSH, F-04 UFW, F-05 secret, F-07 container: tuntas.",
        "F-02 sebagian: broker TLS, dashboard masih HTTP.",
        "F-09 sebagian: log koneksi aktif, belum ada rate limit atau IDS.",
    ], ukuran=14, spasi=10)
    kartu(s, Inches(7.7), Inches(3.3), Inches(4.7), Inches(2.4), KARTU, AMBER)
    teks(s, Inches(8.0), Inches(3.5), Inches(4.1), Inches(0.3), "BELUM SELESAI", ukuran=10, tebal=True, warna=AMBER)
    teks(s, Inches(8.0), Inches(3.9), Inches(4.1), Inches(1.6), [
        "F-08 header versi server",
        "F-09 rate limit / IDS",
        "F-06 Secure Boot tidak dapat dimitigasi di VM SeaBIOS",
    ], ukuran=12, spasi=6)


def slide_ebpf(prs):
    s = kerangka(prs, "Observability eBPF: atribusi write per proses", "R3 \u00b7 Azkal", 11)
    gambar(s, GAMBAR / "bukti-ebpf-tbp2.png", KIRI, Inches(1.5), Inches(8.0), Inches(4.6))
    butir(s, Inches(9.2), Inches(1.7), Inches(3.2), Inches(4.6), [
        "bpftrace v0.17.0, tracepoint syscalls:sys_enter_write.",
        "Lima detik observasi pada lima container.",
        "python 52, mosquitto 48, containerd 24, dockerd 11, containerd-shim 9.",
        "Demo atribusi awal, bukan sensor produksi.",
    ], ukuran=13, spasi=12)
    teks(s, KIRI, Inches(6.3), LEBAR_ISI, Inches(0.4),
         "Demo belum memisahkan write ke tani.db, log, socket, dan pipe. Probe khusus diperlukan untuk analisis produksi.",
         ukuran=12, warna=MUTED)


def slide_penutup(prs):
    s = kerangka(prs, "Kesimpulan dan tindak lanjut", "R1 \u00b7 Dendy", 12)
    teks(s, KIRI, Inches(1.55), Inches(5.6), Inches(0.4), "TERBUKTI PADA PENGUJIAN", ukuran=11, tebal=True, warna=TEAL)
    butir(s, KIRI, Inches(1.95), Inches(5.6), Inches(3.6), [
        "Loss 0% dengan throughput sekitar 49,7 pesan/detik.",
        "Tulis disk turun 88,4%, dari 22,60 ke 2,63 GiB/jam.",
        "Tanpa OOM dan tanpa swap pada beban 50 node.",
        "RTO 18,3 detik dan RPO 43,0 detik dengan data SHA-256 cocok.",
        "Data bertahan setelah container dibuat ulang.",
    ], ukuran=14, spasi=11)
    teks(s, Inches(6.9), Inches(1.55), Inches(5.4), Inches(0.4), "TINDAK LANJUT", ukuran=11, tebal=True, warna=AMBER)
    butir(s, Inches(6.9), Inches(1.95), Inches(5.4), Inches(3.6), [
        "HTTPS dashboard dan penutupan F-08/F-09.",
        "Backup terjadwal sesuai target produksi.",
        "Repositori daring, notulen final, lembar kontribusi.",
        "Rekaman video dan unggahan Drive/LMS.",
    ], ukuran=14, spasi=11)
    kartu(s, KIRI, Inches(5.6), LEBAR_ISI, Inches(1.0), TEAL_MUDA, TEAL)
    teks(s, KIRI + Inches(0.25), Inches(5.8), LEBAR_ISI - Inches(0.5), Inches(0.6),
         "Keterbatasan: satu VM, beban 50 node, dan baseline berbeda lebih dari satu variabel. "
         "Angka berlaku untuk lingkungan ini, belum untuk perangkat keras produksi.", ukuran=12)


def utama():
    prs = Presentation()
    prs.slide_width, prs.slide_height = LEBAR, TINGGI
    slide_judul(prs)
    slide_masalah(prs)
    slide_arsitektur(prs)
    slide_metode(prs)
    slide_kinerja(prs)
    slide_memori(prs)
    slide_log(prs)
    slide_pemulihan(prs)
    slide_persistensi(prs)
    slide_hardening(prs)
    slide_ebpf(prs)
    slide_penutup(prs)
    prs.save(KELUAR)
    print(f"tersimpan: {KELUAR} ({len(prs.slides.__iter__.__self__._sldIdLst)} slide)")


if __name__ == "__main__":
    utama()
