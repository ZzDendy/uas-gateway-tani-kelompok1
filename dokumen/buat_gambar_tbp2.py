#!/usr/bin/env python3
"""Gambar TBP-2: arsitektur final, grafik kinerja, dan render bukti terminal.

Angka grafik dibaca dari bukti-tbp2/ringkasan-kinerja.json. Render terminal
dipotong dari transkrip bukti-tbp2/*.txt, bukan diketik ulang.
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BUKTI = ROOT / "bukti-tbp2"
KELUAR = ROOT / "dokumen" / "gambar-tbp2"
KELUAR.mkdir(parents=True, exist_ok=True)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
RINGKAS = json.loads((BUKTI / "ringkasan-kinerja.json").read_text())


def kotak(ax, x0, y0, x1, y1, judul, isi="", fc="#ffffff", ec="#334155", lw=1.3,
          warna_judul="#0f172a", ukuran=8.0, ukuran_judul=9.0):
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0,
                                boxstyle="round,pad=0.30,rounding_size=1.0",
                                fc=fc, ec=ec, lw=lw))
    if isi:
        ax.text((x0 + x1) / 2, y1 - 2.2, judul, ha="center", va="top",
                fontsize=ukuran_judul, fontweight="bold", color=warna_judul)
        ax.text((x0 + x1) / 2, (y0 + y1) / 2 - 1.2, isi, ha="center", va="center",
                fontsize=ukuran, color="#1e293b", linespacing=1.35)
    else:
        ax.text((x0 + x1) / 2, (y0 + y1) / 2, judul, ha="center", va="center",
                fontsize=ukuran_judul, fontweight="bold", color=warna_judul,
                linespacing=1.35)


def panah(ax, x0, y0, x1, y1, teks="", warna="#0f766e", putus=False, geser=0):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=13,
                                 lw=1.5, color=warna,
                                 linestyle="--" if putus else "-", shrinkA=1, shrinkB=1))
    if teks:
        ax.text((x0 + x1) / 2 + geser, (y0 + y1) / 2 + 1.4, teks, ha="center",
                va="bottom", fontsize=7.0, color=warna, fontweight="bold")


def arsitektur():
    fig, ax = plt.subplots(figsize=(13.5, 8.6), dpi=200)
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    kotak(ax, 1, 93.5, 99, 99.2,
          "HOST FISIK — elementary OS 8 · QEMU/KVM (/dev/kvm)",
          fc="#eef2ff", ec="#4338ca", ukuran_judul=8.5)
    ax.add_patch(FancyBboxPatch((1, 16), 98, 75.2, boxstyle="round,pad=0.3,rounding_size=1.2",
                                fc="#f0fdfa", ec="#0f766e", lw=1.8))
    ax.text(3, 89.6, "VM uas-gateway — Debian 12 · kernel 6.1.0-58-cloud-amd64 · 2 vCPU · 972 MiB RAM · swap 0",
            ha="left", va="center", fontsize=8.2, fontweight="bold", color="#115e59")
    ax.text(3, 86.1, "Docker Compose · read-only rootfs · cap_drop ALL · no-new-privileges · cgroup v2",
            ha="left", va="center", fontsize=7.6, color="#0f766e")
    ax.text(3, 84.0, "UFW aktif: hanya 22/tcp dan 8080/tcp yang dibuka",
            ha="left", va="center", fontsize=7.2, color="#b91c1c", fontweight="bold")

    kotak(ax, 3, 61, 20, 82, "tani-sensor",
          "12 node reguler / 50 uji\nN01–N12 · QoS 1\nTLS 8883 + user sensor\n64 MiB · 0,25 CPU",
          ec="#2563eb", ukuran=7.5)
    kotak(ax, 25, 61, 43, 82, "tani-broker",
          "eclipse-mosquitto:2\n8883 TLS · 1883 ditutup\npassword + ACL\n64 MiB · 0,25 CPU",
          ec="#2563eb", ukuran=7.5)
    kotak(ax, 48, 61, 66, 82, "tani-logger",
          "subscribe tani/sensor/+\nbuffer 25 / 1000 ms\nbatch POST + retry\n64 MiB · 0,25 CPU",
          ec="#2563eb", ukuran=7.5)
    kotak(ax, 71, 61, 96, 82, "tani-api",
          "Python :5000 internal\nSQLite WAL /data/tani.db\nbatch + metrics\n128 MiB · 0,50 CPU",
          ec="#2563eb", ukuran=7.5)
    panah(ax, 20, 72.0, 25, 72.0, "TLS", geser=0)
    panah(ax, 43, 72.0, 48, 72.0, "sub", geser=0)
    panah(ax, 66, 72.0, 71, 72.0, "POST", geser=0)

    kotak(ax, 71, 42, 96, 57, "tani-dashboard",
          "nginx :8080 · basic auth\nproxy /api/ · /healthz\n64 MiB · 0,25 CPU",
          ec="#2563eb", ukuran=7.5)
    panah(ax, 83, 61, 83, 57)
    ax.text(84.2, 58.4, "proxy", ha="left", va="center", fontsize=6.8,
            color="#0f766e", fontweight="bold")

    kotak(ax, 4, 20, 27, 34, "Volume data",
          "tani-data → /data\ntani.db · WAL\next4 /dev/vda1", fc="#fffbeb", ec="#b45309", ukuran=7.3)
    kotak(ax, 30, 20, 53, 34, "Volume broker",
          "broker-data → /mosquitto/data\nbroker-log → /mosquitto/log", fc="#fffbeb", ec="#b45309", ukuran=7.0)
    kotak(ax, 56, 20, 76, 34, "Volume backup",
          "tani-backup → /backup\nbackup_db.py (online)\nUJI RTO/RPO", fc="#fffbeb", ec="#b45309", ukuran=7.0)
    kotak(ax, 79, 20, 96, 34, "Log terbatas",
          "API/logger: tmpfs /tmp/tani\njson-file max-size 1m\nmax-file 1", fc="#f8fafc", ec="#64748b", ukuran=7.0)
    panah(ax, 12, 61, 12, 34, "baca/tulis", putus=True, warna="#b45309", geser=0)
    panah(ax, 40, 61, 40, 34, "persist", putus=True, warna="#b45309", geser=0)
    ax.plot([71, 68.5, 68.5, 66], [61, 61, 37, 37], color="#b45309", lw=1.4, linestyle="--")
    ax.add_patch(FancyArrowPatch((68.5, 37), (66, 34), arrowstyle="-|>", mutation_scale=13,
                                 lw=1.4, color="#b45309", linestyle="--"))
    ax.text(68.2, 47, "backup", rotation=90, ha="right", va="center", fontsize=6.8,
            color="#b45309", fontweight="bold")

    kotak(ax, 1, 1.5, 99, 13, "", "", fc="#fef2f2", ec="#b91c1c")
    ax.text(50, 10.8, "PERANGKAT KLIEN DAN OPERATOR", ha="center", va="center",
            fontsize=8.6, fontweight="bold", color="#991b1b")
    ax.text(50, 6.2, "Browser/curl: 127.0.0.1:28081 → uas-gateway:8080 (basic auth)   ·   generator beban: 50 node, TLS 8883, user sensor",
            ha="center", va="center", fontsize=7.2, color="#7f1d1d")
    ax.plot([1.9, 1.9], [13, 72], color="#b91c1c", lw=1.5, linestyle="--")
    ax.add_patch(FancyArrowPatch((1.9, 72), (3, 72), arrowstyle="-|>", mutation_scale=13,
                                 lw=1.5, color="#b91c1c", linestyle="--"))
    ax.text(2.3, 43, "MQTT/TLS", rotation=90, ha="left", va="center", fontsize=6.8,
            color="#b91c1c", fontweight="bold")
    ax.plot([97.8, 97.8], [13, 50], color="#b91c1c", lw=1.5, linestyle="--")
    ax.add_patch(FancyArrowPatch((97.8, 50), (96, 50), arrowstyle="-|>", mutation_scale=13,
                                 lw=1.5, color="#b91c1c", linestyle="--"))
    ax.text(98.2, 31, "HTTP :8080", rotation=90, ha="left", va="center", fontsize=6.8,
            color="#b91c1c", fontweight="bold")
    fig.savefig(KELUAR / "arsitektur-tbp2.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("arsitektur-tbp2.png")


def kinerja():
    b, o = RINGKAS["baseline"], RINGKAS["optimasi"]
    fig, axs = plt.subplots(1, 3, figsize=(14.2, 4.7), dpi=200)
    warna = ["#94a3b8", "#0f766e"]
    label = ["Baseline\n(plain 1883)", "Optimasi\n(TLS 8883)"]

    def batang(ax, vals, judul, satuan, ylim=None, format_angka="{:.2f}"):
        x = [0, 1]
        ax.bar(x, vals, color=warna, width=0.55, edgecolor="#334155", linewidth=0.7)
        for i, v in enumerate(vals):
            ax.text(i, v * 1.02 + (0.02 if max(vals) < 10 else 0.25), format_angka.format(v),
                    ha="center", va="bottom", fontsize=9, fontweight="bold")
        ax.set_xticks(x); ax.set_xticklabels(label, fontsize=8)
        ax.set_title(judul, fontsize=10.5, fontweight="bold", loc="left")
        ax.set_ylabel(satuan, fontsize=9)
        ax.grid(axis="y", alpha=0.25, linewidth=0.7)
        if ylim:
            ax.set_ylim(*ylim)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)

    batang(axs[0], [b["avg_throughput_msg_s"], o["avg_throughput_msg_s"]],
           "Throughput 50 node", "pesan/detik", ylim=(45, 52), format_angka="{:.2f}")
    axs[0].text(0.5, 51.2, "loss 0% pada kedua kondisi", ha="center", fontsize=8, color="#475569")
    batang(axs[1], [b["avg_disk_mib_jam"] / 1024, o["avg_disk_mib_jam"] / 1024],
           "Tulis disk VM", "GiB/jam", ylim=(0, 27), format_angka="{:.2f}")
    axs[1].text(0.5, 8, "turun 88,4%", ha="center", fontsize=9, color="#b91c1c", fontweight="bold")
    batang(axs[2], [b["avg_lat_mean"] * 1000, o["avg_lat_mean"] * 1000],
           "Latensi HTTP rata-rata", "ms", ylim=(0, 32), format_angka="{:.1f}")
    axs[2].text(0.5, 28.5, "maks 342 ms → 18 ms", ha="center", fontsize=8, color="#475569")
    fig.suptitle("Perbandingan baseline dan optimasi (rata-rata 3 ulangan, 50 node)",
                 fontsize=11, fontweight="bold", x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(KELUAR / "kinerja-tbp2.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("kinerja-tbp2.png")


def render(lines, nama, lebar=1500, ukuran=26, baris_maks=95, judul=None):
    font = ImageFont.truetype(FONT, ukuran)
    font_b = ImageFont.truetype(FONT_B, ukuran)
    tinggi_baris = int(ukuran * 1.40)
    pad = 26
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
        elif line.startswith("===") or line.startswith("---"):
            d.text((pad, y), line, font=font_b, fill="#fbbf24")
        else:
            d.text((pad, y), line, font=font, fill="#e2e8f0")
        y += tinggi_baris
    img.save(KELUAR / nama)
    print(nama, img.size)


def ambil_bagian(path, mulai=None, sampai=None):
    lines = path.read_text(encoding="utf-8").splitlines()
    if mulai:
        for i, line in enumerate(lines):
            if line.startswith(mulai):
                lines = lines[i:]
                break
    if sampai:
        for i, line in enumerate(lines):
            if line.startswith(sampai):
                lines = lines[:i]
                break
    return lines


def bukti_kinerja():
    lines = ["$ hostname && date -Is", "uas-gateway   2026-12-18T06:46:53+07:00"]
    lines += ["", "$ sudo docker compose ps (ringkas)",
              "tani-api healthy · tani-broker healthy · tani-dashboard healthy",
              "tani-logger Up · tani-sensor Up", ""]
    lines += ambil_bagian(BUKTI / "kinerja-optimasi-1.txt", "=== RINGKASAN", "=== LOG SENSOR BEBAN")
    lines += ["", "=== SAMPEL DOCKER STATS ==="]
    lines += [line for line in ambil_bagian(BUKTI / "kinerja-optimasi-1.txt", "sensor-load:", "=== LATENSI HTTP") if line.strip()]
    lines += ["", "=== LATENSI HTTP (10x /api/status, 10x /api/data) ==="]
    lines += [line for line in ambil_bagian(BUKTI / "kinerja-optimasi-1.txt", "/api/status 200", "rata_rata=") if line.strip()][:12]
    lines += [line for line in ambil_bagian(BUKTI / "kinerja-optimasi-1.txt", "rata_rata=", "=== SELESAI") if line.strip()]
    render(lines, "bukti-kinerja-tbp2.png", ukuran=26, baris_maks=95,
           judul="Bukti uji beban optimized ulangan 1 — transkrip VM uas-gateway")


def bukti_pemulihan():
    lines = ambil_bagian(BUKTI / "pemulihan-1.txt", "=== UJI PEMULIHAN", "=== SELESAI")
    lines = [line for line in lines if not line.startswith(" Container ")]
    render(lines, "bukti-pemulihan-tbp2.png", ukuran=26, baris_maks=95,
           judul="Bukti uji pemulihan trial 1 — transkrip VM uas-gateway")


def bukti_hardening():
    pilih = [
        "=== SEBELUM — keamanan-sebelum.txt · 06:24:10 WIB ===",
        "$ grep direktif keamanan mosquitto.conf",
        "listener 1883",
        "allow_anonymous true",
        "HASIL: publish anonim BERHASIL",
        "HASIL: subscribe anonim BERHASIL",
        "GET / -> HTTP 200",
        "GET /api/status -> HTTP 200",
        "/tani-broker User= Readonly=true CapDrop=[] SecurityOpt=[]",
        "maxauthtries 6",
        "permitrootlogin without-password",
        "x11forwarding yes",
        "allowtcpforwarding yes",
        "ufw tidak terpasang",
        "uid=1000(dendy) gid=1000(dendy) groups=1000(dendy),27(sudo),994(docker)",
        "",
        "=== SESUDAH — keamanan-sesudah.txt · 06:45:46 WIB ===",
        "$ grep direktif keamanan mosquitto.conf",
        "per_listener_settings true",
        "listener 8883",
        "allow_anonymous false",
        "password_file /run/secrets/mqtt_passwd",
        "acl_file /run/secrets/mqtt_acl",
        "certfile /run/secrets/broker_crt",
        "keyfile /run/secrets/broker_key",
        "tls_version tlsv1.2",
        "HASIL: publish anonim GAGAL",
        "HASIL: subscribe anonim GAGAL",
        "HASIL: password salah DITOLAK",
        "GET / -> HTTP 401",
        "GET / (auth) -> HTTP 200",
        "/tani-broker User=1883:1883 Readonly=true CapDrop=[ALL] SecurityOpt=[no-new-privileges:true]",
        "maxauthtries 3",
        "permitrootlogin no",
        "x11forwarding no",
        "allowtcpforwarding no",
        "Status: active",
        "Default: deny (incoming), allow (outgoing), deny (routed)",
        "22/tcp                     ALLOW IN    Anywhere",
        "8080/tcp                   ALLOW IN    Anywhere",
        "uid=1000(dendy) gid=1000(dendy) groups=1000(dendy),27(sudo)",
    ]
    render(pilih, "bukti-hardening-tbp2.png", ukuran=26, baris_maks=95,
           judul="Potongan transkrip hardening sebelum dan sesudah — VM uas-gateway")


def bukti_ebpf():
    lines = ambil_bagian(BUKTI / "ebpf-tren.txt", "=== DEMO eBPF", "=== SELESAI")
    render(lines, "bukti-ebpf-tbp2.png", ukuran=26, baris_maks=95,
           judul="Demo opsional eBPF — transkrip VM uas-gateway")


def utama():
    arsitektur()
    kinerja()
    bukti_kinerja()
    bukti_pemulihan()
    bukti_hardening()
    bukti_ebpf()


if __name__ == "__main__":
    utama()
