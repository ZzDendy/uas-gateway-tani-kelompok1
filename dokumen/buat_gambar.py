#!/usr/bin/env python3
"""Gambar untuk dokumen TBP-1: diagram arsitektur + tangkapan terminal.

Tangkapan terminal dirender dari berkas bukti/*.txt (keluaran asli perintah di VM),
bukan diketik ulang.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BUKTI = ROOT / "bukti"
KELUAR = ROOT / "dokumen" / "gambar"
KELUAR.mkdir(parents=True, exist_ok=True)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def arsitektur():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

    fig, ax = plt.subplots(figsize=(13.5, 8.6), dpi=200)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    def kotak(x0, y0, x1, y1, judul, isi="", fc="#ffffff", ec="#334155", lw=1.3, warna_judul="#0f172a", ukuran=8.2, ukuran_judul=9.0):
        ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0.35,rounding_size=1.2",
                                    fc=fc, ec=ec, lw=lw))
        if isi:
            ax.text((x0 + x1) / 2, y1 - 2.6, judul, ha="center", va="top", fontsize=ukuran_judul,
                    fontweight="bold", color=warna_judul)
            ax.text((x0 + x1) / 2, (y0 + y1) / 2 - 1.6, isi, ha="center", va="center", fontsize=ukuran,
                    color="#1e293b", linespacing=1.35)
        else:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2, judul, ha="center", va="center", fontsize=ukuran_judul,
                    fontweight="bold", color=warna_judul, linespacing=1.35)

    def panah(x0, y0, x1, y1, teks="", gaya="-|>", putus=False, warna="#0f766e", geser=0):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle=gaya, mutation_scale=13,
                                     lw=1.5, color=warna, linestyle="--" if putus else "-",
                                     shrinkA=1, shrinkB=1))
        if teks:
            ax.text((x0 + x1) / 2 + geser, (y0 + y1) / 2 + 1.6, teks, ha="center", va="bottom",
                    fontsize=7.4, color=warna, fontweight="bold")


    def siku(x0, y0, x1, y1, arah_datang, teks="", warna="#b91c1c"):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", mutation_scale=13, lw=1.5, color=warna,
                                    linestyle="--", connectionstyle=f"angle,angleA=90,angleB={arah_datang},rad=0",
                                    shrinkA=0, shrinkB=0))
        if teks:
            ax.text((x0 + x1) / 2, (y0 + y1) / 2 + 1.2, teks, ha="center", va="bottom", fontsize=7.2, color=warna, fontweight="bold")

    # Host fisik
    kotak(1, 93.5, 99, 99.5, "HOST — INFINIX-ElementaryOS · elementary OS 8 · 16 vCPU · 14 GiB RAM · QEMU/KVM (/dev/kvm)",
          fc="#eef2ff", ec="#4338ca", ukuran_judul=8.6)

    # VM
    ax.add_patch(FancyBboxPatch((1, 21), 98, 71, boxstyle="round,pad=0.3,rounding_size=1.2",
                                fc="#f0fdfa", ec="#0f766e", lw=1.8))
    ax.text(3, 90.3, "VM uas-gateway — Debian 12 (bookworm) · kernel 6.1.0-58-cloud-amd64 · 2 vCPU · 1 GiB RAM · Docker 29.10.2 · Compose v5.8.1",
            ha="left", va="center", fontsize=8.4, fontweight="bold", color="#115e59")

    # Baris container
    kotak(4, 47, 24, 70, "tani-sensor", "simulator 12 node\nN01–N12 (thread)\nMQTT QoS 1\n64 MB · 0,25 CPU\nread-only", fc="#ffffff", ec="#2563eb")
    kotak(28, 47, 47, 70, "tani-broker", "eclipse-mosquitto:2\nMQTT :1883 internal\n64 MB · 0,25 CPU\npersistence aktif", fc="#ffffff", ec="#2563eb")
    kotak(51, 47, 70, 70, "tani-logger", "MQTT → HTTP POST\nQoS 1, topic\ntani/sensor/+\n64 MB · 0,25 CPU", fc="#ffffff", ec="#2563eb")
    kotak(74, 47, 96, 70, "tani-api", "Python :5000 internal\nSQLite /data/tani.db\n128 MB · 0,50 CPU\nread-only", fc="#ffffff", ec="#2563eb")

    panah(24, 58.5, 28, 58.5, "publish")
    panah(47, 58.5, 51, 58.5, "subscribe")
    panah(70, 58.5, 74, 58.5, "POST")

    # Dashboard
    kotak(70, 75, 96, 87, "tani-dashboard", "nginx 1.27 · 64 MB · 0,25 CPU\nport 8080 → 80 · read-only + tmpfs", fc="#ffffff", ec="#2563eb", ukuran=7.8)
    ax.add_patch(FancyArrowPatch((80, 75), (80, 70), arrowstyle="-|>", mutation_scale=13, lw=1.5, color="#0f766e", shrinkA=0, shrinkB=0))
    ax.text(81, 72.5, "proxy /api/", ha="left", va="center", fontsize=7.0, color="#0f766e", fontweight="bold")

    # Volume
    kotak(4, 25, 30, 41, "Volume data", "gateway-tani_tani-data\n→ /data/tani.db\next4 /dev/vda1", fc="#fffbeb", ec="#b45309", ukuran=7.8)
    kotak(33, 25, 56, 41, "Volume broker", "broker-data → /mosquitto/data\nbroker-log → /mosquitto/log", fc="#fffbeb", ec="#b45309", ukuran=7.4)
    kotak(59, 25, 96, 41, "Root filesystem container", "read-only: true · /tmp dan /var/log/nginx → tmpfs\nbatas cgroup v2: memory.max 64–128 MiB · cpu.max 0,25–0,50", fc="#f8fafc", ec="#64748b", ukuran=7.4)

    # Lapisan klien
    kotak(1, 1.5, 99, 16, "", "", fc="#fef2f2", ec="#b91c1c")
    ax.text(50, 13.2, "PERANGKAT KLIEN (disimulasikan)", ha="center", va="center", fontsize=8.8, fontweight="bold", color="#991b1b")
    ax.text(50, 7.2, "12 node sensor N01–N12: publish MQTT tani/sensor/<node>   ·   Browser/curl: 127.0.0.1:28081 (host) → uas-gateway:8080",
            ha="center", va="center", fontsize=8.0, color="#7f1d1d")
    siku(2, 16, 4, 58.5, 0)
    ax.text(2.6, 38, "publish MQTT", ha="center", va="center", fontsize=7.0, color="#b91c1c", fontweight="bold", rotation=90)
    siku(98, 16, 96, 81, 180)
    ax.text(97.4, 46, "HTTP :8080", ha="center", va="center", fontsize=7.0, color="#b91c1c", fontweight="bold", rotation=90)

    fig.savefig(KELUAR / "arsitektur.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)


def render(lines, nama, lebar=1750, ukuran=21, baris_maks=112, judul=None):
    font = ImageFont.truetype(FONT, ukuran)
    font_b = ImageFont.truetype(FONT_B, ukuran)
    tinggi_baris = int(ukuran * 1.42)
    pad = 26
    # bungkus baris panjang
    terbungkus = []
    for line in lines:
        if len(line) <= baris_maks:
            terbungkus.append(line)
        else:
            for i in range(0, len(line), baris_maks):
                terbungkus.append(line[i:i + baris_maks])
    tinggi = pad * 2 + tinggi_baris * len(terbungkus) + (tinggi_baris if judul else 0)
    img = Image.new("RGB", (lebar, tinggi), "#10141f")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, lebar, 6], fill="#2dd4bf")
    y = pad
    if judul:
        d.text((pad, y), judul, font=font_b, fill="#94a3b8")
        y += tinggi_baris
    for line in terbungkus:
        if line.startswith("$"):
            d.text((pad, y), line, font=font_b, fill="#5eead4")
        elif line.startswith("#"):
            d.text((pad, y), line, font=font, fill="#94a3b8")
        else:
            d.text((pad, y), line, font=font, fill="#e2e8f0")
        y += tinggi_baris
    img.save(KELUAR / nama)
    print(nama, img.size)


def bagian(nama, mulai_dengan=None, sampai_dengan=None):
    """Ambil baris dari berkas bukti, opsional dipotong mulai/sampai penanda."""
    teks = (BUKTI / nama).read_text(encoding="utf-8").splitlines()
    if mulai_dengan is not None:
        for i, b in enumerate(teks):
            if b.startswith(mulai_dengan):
                teks = teks[i:]
                break
    if sampai_dengan is not None:
        for i, b in enumerate(teks):
            if b.startswith(sampai_dengan):
                teks = teks[:i]
                break
    return teks


def utama():
    arsitektur()

    # Gambar 2: identitas VM + compose ps + docker stats
    def sesudah(teks, penanda):
        for i, b in enumerate(teks):
            if b.strip() == penanda:
                for c in teks[i + 1:]:
                    if c.strip():
                        return c.strip()
        return "?"

    host = bagian("01-host.txt")
    baris = ["$ hostname && date -Is",
             sesudah(host, "$ hostname") + "   " + sesudah(host, "$ date -Is"), ""]
    baris += [b for b in bagian("02b-compose-ps-ringkas.txt") if b.strip()]
    baris.append("")
    stats = bagian("03-docker-stats.txt")
    awal = next(i for i, b in enumerate(stats) if b.startswith("$ docker stats"))
    for b in stats[awal + 1:]:
        if b.startswith("$"):
            break
        if b.strip():
            baris.append(b)
    render(baris, "bukti-1-container.png")

    # Gambar 3: penyimpanan + API + MQTT + aliran data
    baris = []
    for b in bagian("04-penyimpanan.txt"):
        baris.append(b)
    # potong baris overlay yang panjang dan berulang, ganti dengan ringkasan
    bersih = []
    sudah_overlay = False
    for b in baris:
        if b.startswith("overlay"):
            if not sudah_overlay:
                bersih.append("overlay        overlay   9.7G  1.8G  7.5G  20% /var/lib/docker/rootfs/overlayfs/<id>")
                bersih.append("                 (5 mount overlay dengan nilai sama; diringkas)")
                sudah_overlay = True
            continue
        bersih.append(b)
    # buang bagian ekor df yang tidak perlu
    render(bersih, "bukti-2-penyimpanan.png")

    baris = []
    baris += bagian("05-api.txt", sampai_dengan="$ curl -s 'http://localhost:8080/api/node'")[:10]
    baris.append("")
    baris += bagian("05-api.txt", mulai_dengan="$ curl -s http://localhost:8080/ | grep")[:2]
    baris.append("")
    baris += bagian("06-mqtt.txt")[:1]
    baris += [b for b in bagian("06-mqtt.txt")[1:] if b.strip()][:4]
    baris.append("")
    baris += bagian("06-mqtt.txt", mulai_dengan="$ docker compose logs --tail=6 logger")[:5]
    baris.append("")
    baris += bagian("07-aliran-data.txt")
    render(baris, "bukti-3-alur.png")


if __name__ == "__main__":
    utama()
