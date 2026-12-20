#!/usr/bin/env python3
"""Generator data dummy Gateway Smart Farming (Kelas C).

Membuat basis data SQLite berisi node sensor, riwayat pembacaan 24 jam, dan aktuator
(pompa dan katup irigasi). SEMUA DATA FIKTIF.

Pemakaian:  python3 generate_data.py [path_db]
"""
import math
import os
import random
import sqlite3
import sys
from datetime import datetime, timedelta

DB = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("TANI_DB", "../data/tani.db")
random.seed(2026)

ZONA = {"A": "Blok A - Cabai", "B": "Blok B - Tomat", "C": "Blok C - Sayuran daun", "D": "Blok D - Pembibitan"}

os.makedirs(os.path.dirname(os.path.abspath(DB)), exist_ok=True)
if os.path.exists(DB):
    os.remove(DB)
con = sqlite3.connect(DB)
cur = con.cursor()
cur.executescript("""
CREATE TABLE node (id_node TEXT PRIMARY KEY, zona TEXT, keterangan TEXT, baterai INTEGER);
CREATE TABLE pembacaan (id INTEGER PRIMARY KEY AUTOINCREMENT, id_node TEXT, waktu TEXT,
                        suhu REAL, kelembapan_udara REAL, kelembapan_tanah REAL, cahaya INTEGER);
CREATE INDEX idx_pembacaan_node ON pembacaan(id_node, id);
CREATE TABLE aktuator (id_aktuator TEXT PRIMARY KEY, jenis TEXT, zona TEXT, status TEXT,
                       diubah TEXT);
CREATE TABLE log_kendali (id INTEGER PRIMARY KEY AUTOINCREMENT, id_aktuator TEXT, aksi TEXT,
                          waktu TEXT DEFAULT CURRENT_TIMESTAMP);
""")

nodes = []
for i in range(1, 13):
    zona = "ABCD"[(i - 1) // 3]
    nodes.append((f"N{i:02d}", zona, f"Sensor {i} di {ZONA[zona]}", random.randint(35, 100)))
cur.executemany("INSERT INTO node VALUES (?,?,?,?)", nodes)

# Riwayat 24 jam terakhir, satu pembacaan tiap 5 menit per node (288 x 12 baris).
sekarang = datetime.now().replace(second=0, microsecond=0)
rows = []
for id_node, zona, _, _ in nodes:
    tanah = random.uniform(45, 70)
    for k in range(288, 0, -1):
        t = sekarang - timedelta(minutes=5 * k)
        jam = t.hour + t.minute / 60
        siang = max(0.0, math.sin((jam - 6) / 12 * math.pi))
        suhu = 22 + 9 * siang + random.uniform(-0.8, 0.8)
        udara = 88 - 25 * siang + random.uniform(-3, 3)
        tanah = max(18, tanah - random.uniform(0.02, 0.12) * (1 + siang))  # tanah makin kering
        cahaya = int(60000 * siang + random.uniform(0, 400))
        rows.append((id_node, t.isoformat(timespec="seconds"), round(suhu, 1), round(udara, 1),
                     round(tanah, 1), cahaya))
cur.executemany("INSERT INTO pembacaan (id_node, waktu, suhu, kelembapan_udara, kelembapan_tanah, cahaya) "
                "VALUES (?,?,?,?,?,?)", rows)

akt = []
for z in "ABCD":
    akt.append((f"POMPA-{z}", "pompa", z, "mati", sekarang.isoformat(timespec="seconds")))
    akt.append((f"KATUP-{z}", "katup", z, "tertutup", sekarang.isoformat(timespec="seconds")))
cur.executemany("INSERT INTO aktuator VALUES (?,?,?,?,?)", akt)
con.commit()
print(f"Basis data dibuat: {DB}")
print(f"  node       : {len(nodes)}")
print(f"  pembacaan  : {len(rows)}")
print(f"  aktuator   : {len(akt)}")
con.close()
