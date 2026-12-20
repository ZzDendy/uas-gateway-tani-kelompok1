#!/usr/bin/env python3
"""Simulator node sensor Smart Farming (Kelas C).

Setiap node sensor dijalankan sebagai satu thread yang mengirim pembacaan ke gateway
secara berkala melalui HTTP POST /api/sensor. Tanah perlahan mengering; jika pompa
zona dinyalakan dari dashboard, kelembapan tanah node di zona itu naik kembali.

Pemakaian:
  python3 simulasi_sensor.py                    # 12 node, tiap 2 detik, selama 60 detik
  python3 simulasi_sensor.py --interval 1 --durasi 300
  python3 simulasi_sensor.py --url http://localhost/api
"""
import argparse
import json
import random
import threading
import time
import urllib.error
import urllib.request

p = argparse.ArgumentParser(description="Simulator node sensor Smart Farming")
p.add_argument("--url", default="http://localhost/api", help="alamat API gateway")
p.add_argument("--node", type=int, default=12, help="jumlah node (maks 12)")
p.add_argument("--interval", type=float, default=2.0, help="jeda antar-pengiriman per node (detik)")
p.add_argument("--durasi", type=float, default=60.0, help="lama simulasi (detik)")
arg = p.parse_args()

hitung = {"ok": 0, "gagal": 0}
kunci_hitung = threading.Lock()
selesai = time.time() + arg.durasi


def get_json(path):
    with urllib.request.urlopen(arg.url + path, timeout=5) as r:
        return json.load(r)


def node(id_node, zona):
    tanah = random.uniform(35, 60)
    while time.time() < selesai:
        try:
            pompa = {a["id_aktuator"]: a["status"] for a in get_json("/aktuator")}
            if pompa.get(f"POMPA-{zona}") == "nyala":
                tanah = min(80.0, tanah + random.uniform(2, 4))
            else:
                tanah = max(15.0, tanah - random.uniform(0.3, 1.0))
            data = {"node": id_node, "suhu": round(random.uniform(24, 33), 1),
                    "kelembapan_udara": round(random.uniform(55, 90), 1),
                    "kelembapan_tanah": round(tanah, 1), "cahaya": random.randint(5000, 60000)}
            req = urllib.request.Request(arg.url + "/sensor", data=json.dumps(data).encode(),
                                         headers={"Content-Type": "application/json"}, method="POST")
            urllib.request.urlopen(req, timeout=5).read()
            with kunci_hitung:
                hitung["ok"] += 1
        except (urllib.error.URLError, OSError):
            with kunci_hitung:
                hitung["gagal"] += 1
        time.sleep(arg.interval)


threads = []
for i in range(1, min(arg.node, 12) + 1):
    t = threading.Thread(target=node, args=(f"N{i:02d}", "ABCD"[(i - 1) // 3]), name=f"node-N{i:02d}")
    t.start()
    threads.append(t)
print(f"Simulasi {len(threads)} node berjalan {arg.durasi:.0f} detik (Ctrl+C untuk berhenti lebih cepat)...")
try:
    for t in threads:
        t.join()
except KeyboardInterrupt:
    selesai = 0
    print("\nMenghentikan simulasi...")
print(f"Selesai. Terkirim: {hitung['ok']}, gagal: {hitung['gagal']}")
