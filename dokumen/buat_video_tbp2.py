#!/usr/bin/env python3
"""Bangun video dasar TBP-2 (tanpa suara) untuk didub anggota Kelompok 1.

Isi: 12 slide dari PDF salindia, diselingi 3 klip demo terminal VM
uas-gateway yang direkam nyata dengan Xvfb + xterm + ffmpeg x11grab.
Sesi SSH interaktif mengetik perintah baca ke bash VM dan output yang tampil
adalah output asli (bukan gambar tempelan). Total target 11:30.

Pemakaian: python3 dokumen/buat_video_tbp2.py
Keluaran: dokumen/TBP-2_Video_Dasar_Kelompok1.mp4
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

AKAR = Path(__file__).resolve().parent.parent
DOK = AKAR / "dokumen"
KERJA = Path("/tmp/video-tbp2")
PDF_SALINDIA = DOK / "TBP-2_Presentasi_Kelompok1.pdf"
KELUARAN = DOK / "TBP-2_Video_Dasar_Kelompok1.mp4"
TARGET_DETIK = 690
TAMPILAN = ":97"
KUNCI_SSH = AKAR / "vm" / "id_ed25519"
PORT_SSH = 2223
FONT_TEBAL = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT_BIASA = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"

# Tata letak terminal 180x44 sel; jendela xterm mulai di y=64 (bawah bilah judul).
KOLOM, BARIS = 180, 44
JENDELA_Y = 64
BILAH_ATAS, BILAH_BAWAH = 64, 44

# Porsi slide (detik) sebelum diskalakan agar total pas TARGET_DETIK.
PORSI_SLIDE = [40, 60, 40, 70, 30, 30, 30, 40, 40, 60, 40, 90]

# Klip demo: (perintah, jeda setelah Enter). Elemen ketiga True berarti kirim
# Ctrl+C setelah jeda (untuk bpftrace yang berhenti saat diinterupsi).
DEMO = {
    "demo-a": {
        "label": "Segmen 3 - Arsitektur lima container",
        "langkah": [
            ("hostname", 1.5),
            ("date -Is", 2.2),
            ('sudo docker compose ps --format "table {{.Name}}\\t{{.Image}}\\t{{.Status}}"', 8.0),
            ("sudo docker inspect --format '{{.Name}} {{.Config.User}} ro={{.HostConfig.ReadonlyRootfs}} {{.HostConfig.CapDrop}}' $(sudo docker compose ps -q)", 10.0),
        ],
    },
    "demo-b": {
        "label": "Segmen 7 - Dashboard auth, SQLite WAL, eBPF",
        "langkah": [
            ('curl -s -o /dev/null -w "%{http_code}\\n" http://127.0.0.1:8080/', 2.5),
            ('curl -s -u "tani:$DASH_PASS" -o /dev/null -w "%{http_code}\\n" http://127.0.0.1:8080/', 3.5),
            ("sudo docker compose exec -T api python -c \\\n\"import sqlite3 as s; d=s.connect('/data/tani.db')\nprint('baris:', d.execute('select count(*) from pembacaan').fetchone()[0])\nprint('journal:', d.execute('pragma journal_mode').fetchone()[0])\"", 5.0),
            ("sudo bpftrace -e 'tracepoint:syscalls:sys_enter_write { @[comm] = count(); }'", 6.5, True),
        ],
    },
    "demo-c": {
        "label": "Segmen 9 - Demo terminal dan penutup",
        "langkah": [
            ("hostname", 1.5),
            ("date -Is", 2.0),
            ("uname -r", 1.3),
            ("free -m | head -2", 2.3),
            ('sudo docker compose ps --format "table {{.Name}}\\t{{.Status}}"', 5.5),
            ('sudo docker stats --no-stream --format "table {{.Name}}\\t{{.CPUPerc}}\\t{{.MemUsage}}"', 5.5),
            ("sudo docker volume ls | grep gateway-tani", 4.0),
            ("sudo ufw status | head -6", 3.2),
            ("date -Is", 3.0),
        ],
    },
}

# Urutan akhir: slide 1-3, demo A, slide 4-11, demo B, slide 12, demo C.
URUTAN = [
    ("slide", 1), ("slide", 2), ("slide", 3), ("demo", "demo-a"),
    ("slide", 4), ("slide", 5), ("slide", 6), ("slide", 7),
    ("slide", 8), ("slide", 9), ("slide", 10), ("slide", 11),
    ("demo", "demo-b"), ("slide", 12), ("demo", "demo-c"),
]

SKRIP_DRIVER = r'''
import json, subprocess, sys, threading, time

spek = json.load(open(sys.argv[1], encoding="utf-8"))
log = sys.argv[2]
argv = ["ssh", "-tt", "-i", spek["kunci"],
        "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null",
        "-o", "LogLevel=ERROR", "-o", "ConnectTimeout=8",
        "-p", str(spek["port"]), "dendy@127.0.0.1",
        "stty rows %d cols %d 2>/dev/null; cd /opt/proyek && exec bash --rcfile /tmp/demo-video-rc.sh -i"
        % (spek["baris"], spek["kolom"])]
# stdin berupa pipa (perintah diketik), stdout langsung ke layar xterm (output asli).
proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=sys.stdout,
                        stderr=subprocess.PIPE)

def tulis(teks):
    proc.stdin.write(teks.encode("utf-8"))
    proc.stdin.flush()

def _buang_stderr():
    try:
        proc.stderr.read()
    except Exception:
        pass
threading.Thread(target=_buang_stderr, daemon=True).start()

try:
    time.sleep(3.5)
    t_mulai = time.time()
    tulis("clear\r")
    time.sleep(0.8)
    cps = float(spek.get("cps", 45))
    for langkah in spek["langkah"]:
        cmd, jeda = langkah[0], langkah[1]
        kirim_int = len(langkah) > 2 and langkah[2]
        for i, baris in enumerate(cmd.split("\n")):
            if i:
                tulis("\r")
                time.sleep(0.3)
            for ch in baris:
                tulis(ch)
                time.sleep(1.0 / cps)
        tulis("\r")
        time.sleep(jeda)
        if kirim_int:
            tulis("\x03")
            time.sleep(2.6)
    t_selesai = time.time()
    json.dump({"mulai": t_mulai, "selesai": t_selesai},
              open(log, "w", encoding="utf-8"))
    time.sleep(1.5)
    tulis("exit\r")
    time.sleep(0.5)
except Exception as e:
    json.dump({"galat": repr(e)}, open(log, "w", encoding="utf-8"))

try:
    proc.wait(timeout=10)
except Exception:
    proc.kill()
if proc.returncode not in (0, None) and not open(log).read():
    json.dump({"galat": "ssh rc=%s" % proc.returncode}, open(log, "w"))
'''

RC_VM = """PS1='\\[\\e[1;32m\\]\\u@\\h\\[\\e[0m\\]:\\[\\e[1;34m\\]\\w\\[\\e[0m\\]\\$ '
PS2='> '
export DASH_PASS='tani-demo-2026'
"""


def jalankan(cmd, **kw):
    hasil = subprocess.run(cmd, **kw)
    if hasil.returncode != 0:
        raise SystemExit(f"gagal: {' '.join(map(str, cmd))}")
    return hasil


def ssh_vm(perintah):
    return jalankan([str(AKAR / "vm" / "ssh.sh"), perintah],
                    capture_output=True, text=True, check=False)


def siapkan_slide():
    for f in KERJA.glob("slide-*.png"):
        f.unlink()
    jalankan(["pdftoppm", "-png", "-scale-to-x", "1920", "-scale-to-y", "1080",
              str(PDF_SALINDIA), str(KERJA / "slide")])
    hasil = sorted(KERJA.glob("slide-*.png"))
    assert len(hasil) == 12, f"jumlah slide {len(hasil)}"
    return hasil


def siapkan_rc_vm():
    rc = KERJA / "demo-video-rc.sh"
    rc.write_text(RC_VM, encoding="utf-8")
    jalankan(["scp", "-i", str(KUNCI_SSH), "-o", "StrictHostKeyChecking=no",
              "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR",
              "-P", str(PORT_SSH), str(rc), "dendy@127.0.0.1:/tmp/demo-video-rc.sh"])
    jalankan(["ssh", "-i", str(KUNCI_SSH), "-o", "StrictHostKeyChecking=no",
              "-o", "UserKnownHostsFile=/dev/null", "-o", "LogLevel=ERROR",
              "-p", str(PORT_SSH), "dendy@127.0.0.1", "chmod 600 /tmp/demo-video-rc.sh"])


def teks_file(nama, isi):
    p = KERJA / nama
    p.write_text(isi, encoding="utf-8")
    return p


def rekam_klip(nama, tanggal_vm):
    spek = {
        "kolom": KOLOM, "baris": BARIS, "cps": 45,
        "kunci": str(KUNCI_SSH), "port": PORT_SSH,
        "langkah": DEMO[nama]["langkah"],
    }
    spek_path = KERJA / f"{nama}-spek.json"
    spek_path.write_text(json.dumps(spek), encoding="utf-8")
    waktu_path = KERJA / f"{nama}-waktu.json"
    if waktu_path.exists():
        waktu_path.unlink()
    rekam = KERJA / f"{nama}-rekam.mp4"

    rekam0 = time.time()
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
         "-f", "x11grab", "-draw_mouse", "0",
         "-video_size", "1920x1080", "-framerate", "30", "-i", TAMPILAN,
         "-c:v", "libx264", "-preset", "ultrafast", "-crf", "14",
         "-g", "30", "-pix_fmt", "yuv420p", str(rekam)],
        stdin=subprocess.PIPE)
    time.sleep(1.0)
    xterm = subprocess.Popen(
        ["xterm", "-display", TAMPILAN, "-fa", "DejaVu Sans Mono", "-fs", "13",
         "-bg", "#0d1117", "-fg", "#d8dee9",
         "-geometry", f"{KOLOM}x{BARIS}+0+{JENDELA_Y}", "-bw", "0", "-u8",
         "-T", "uas-gateway",
         "-e", sys.executable, str(KERJA / "driver.py"),
         str(spek_path), str(waktu_path)])
    try:
        xterm.wait(timeout=240)
    finally:
        if xterm.poll() is None:
            xterm.kill()
        ff.stdin.write(b"q")
        ff.stdin.flush()
        ff.wait(timeout=60)

    waktu = json.loads(waktu_path.read_text(encoding="utf-8"))
    if "galat" in waktu:
        raise SystemExit(f"driver gagal: {waktu['galat']}")
    ss = max(0.0, waktu["mulai"] - rekam0 - 0.5)
    dur = (waktu["selesai"] - waktu["mulai"]) + 0.5 + 1.2

    kiri = teks_file(f"{nama}-atas-kiri.txt",
                     f"uas-gateway  ·  {tanggal_vm}  ·  {DEMO[nama]['label']}")
    kanan = teks_file(f"{nama}-atas-kanan.txt", "Demo TBP-2 · Kelompok 1 · Sistem Operasi")
    bawah = teks_file(
        f"{nama}-bawah.txt",
        "Sesi SSH nyata ke VM uas-gateway; terminal direkam via Xvfb + xterm + ffmpeg (VM tanpa desktop).")
    vf = (
        f"drawbox=x=0:y=0:w=1920:h={BILAH_ATAS}:color=0x111a2b:t=fill,"
        f"drawtext=fontfile={FONT_TEBAL}:textfile={kiri}:fontsize=26:fontcolor=0xe6edf3:x=28:y=17,"
        f"drawtext=fontfile={FONT_BIASA}:textfile={kanan}:fontsize=22:fontcolor=0x9fb3c8:x=w-tw-28:y=20,"
        f"drawbox=x=0:y={1080 - BILAH_BAWAH}:w=1920:h={BILAH_BAWAH}:color=0x111a2b:t=fill,"
        f"drawtext=fontfile={FONT_BIASA}:textfile={bawah}:fontsize=20:fontcolor=0x9fb3c8:x=28:y={1080 - BILAH_BAWAH + 11}"
    )
    klip = KERJA / f"{nama}.mp4"
    jalankan(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
              "-i", str(rekam), "-ss", f"{ss:.2f}", "-t", f"{dur:.2f}",
              "-vf", vf, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
              "-pix_fmt", "yuv420p", "-r", "30", "-an", str(klip)])
    dur_nyata = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(klip)]).decode().strip())
    print(f"  {nama}: rekam {waktu['selesai'] - waktu['mulai']:.1f} dtk -> klip {dur_nyata:.1f} dtk")
    return klip, dur_nyata


def potong_slide(png, detik, nomor):
    out = KERJA / f"segmen-slide-{nomor:02d}.mp4"
    jalankan(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
              "-loop", "1", "-framerate", "30", "-t", f"{detik:.3f}", "-i", str(png),
              "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
              "-pix_fmt", "yuv420p", "-r", "30", "-g", "60", "-an", str(out)])
    return out


def main():
    for alat in ("ffmpeg", "ffprobe", "pdftoppm", "Xvfb", "xterm", "xsetroot"):
        if not shutil.which(alat):
            raise SystemExit(f"alat tidak ada: {alat}")
    assert PDF_SALINDIA.exists(), PDF_SALINDIA
    KERJA.mkdir(parents=True, exist_ok=True)
    (KERJA / "driver.py").write_text(SKRIP_DRIVER, encoding="utf-8")

    tanggal = ssh_vm("date -Is").stdout.strip()
    assert tanggal.startswith("2026-12-18"), tanggal
    tanggal_vm = "18 Des 2026"
    siapkan_rc_vm()
    slides = siapkan_slide()

    xvfb = subprocess.Popen(["Xvfb", TAMPILAN, "-screen", "0", "1920x1080x24",
                             "-nolisten", "tcp", "-nocursor"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            cek = subprocess.run(["xsetroot", "-display", TAMPILAN, "-solid", "#0b1220"],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if cek.returncode == 0:
                break
            time.sleep(0.1)
        else:
            raise SystemExit("Xvfb gagal siap")

        klip_demo = {}
        print("Merekam demo terminal ...")
        for nama in DEMO:
            klip, dur = rekam_klip(nama, tanggal_vm)
            klip_demo[nama] = (klip, dur)
    finally:
        xvfb.terminate()
        try:
            xvfb.wait(timeout=10)
        except subprocess.TimeoutExpired:
            xvfb.kill()

    total_demo = sum(d for _, d in klip_demo.values())
    sisa_slide = TARGET_DETIK - total_demo
    skala = sisa_slide / sum(PORSI_SLIDE)
    dur_slide = [round(x * skala, 2) for x in PORSI_SLIDE]
    # Koreksi pembulatan pada slide terakhir supaya total tepat.
    dur_slide[-1] = round(sisa_slide - sum(dur_slide[:-1]), 2)

    segmen = {}
    for i, png in enumerate(slides, start=1):
        segmen[("slide", i)] = potong_slide(png, dur_slide[i - 1], i)
    for nama, (klip, _) in klip_demo.items():
        segmen[("demo", nama)] = klip

    daftar = KERJA / "daftar-concat.txt"
    with open(daftar, "w", encoding="utf-8") as f:
        for kunci in URUTAN:
            f.write(f"file '{segmen[kunci]}'\n")

    jalankan(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
              "-f", "concat", "-safe", "0", "-i", str(daftar),
              "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
              "-map", "0:v", "-map", "1:a",
              "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
              "-pix_fmt", "yuv420p", "-r", "30",
              "-c:a", "aac", "-b:a", "64k", "-shortest",
              "-movflags", "+faststart", str(KELUARAN)])

    dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(KELUARAN)]).decode().strip())
    print(f"selesai: {KELUARAN} ({dur:.1f} dtk)")
    assert 600 <= dur <= 720, dur
    (KERJA / "ringkasan.json").write_text(json.dumps({
        "tanggal_vm": tanggal, "durasi": dur,
        "durasi_slide": dur_slide,
        "durasi_demo": {k: v[1] for k, v in klip_demo.items()},
    }, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
