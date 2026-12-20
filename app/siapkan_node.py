#!/usr/bin/env python3
"""Pastikan node N01..N50 tersedia untuk uji beban TBP-2.

Node N01..N12 sudah dibuat generate_data.py. Skrip ini menambah node uji
N13..N50 tanpa menghapus data yang ada, sehingga uji 50 node bisa memakai
identitas node yang berbeda-beda.
"""
import os
import sqlite3
import sys

DB = os.environ.get("TANI_DB", "/data/tani.db")
JUMLAH = int(sys.argv[1]) if len(sys.argv) > 1 else 50
ZONA = "ABCD"

con = sqlite3.connect(DB)
tambah = 0
for i in range(1, JUMLAH + 1):
    id_node = f"N{i:02d}"
    if i <= 12:
        zona = ZONA[(i - 1) // 3]
    else:
        zona = ZONA[(i - 13) % len(ZONA)]
    cur = con.execute(
        "INSERT INTO node (id_node, zona, keterangan, baterai) VALUES (?,?,?,?) "
        "ON CONFLICT(id_node) DO UPDATE SET zona=excluded.zona, keterangan=excluded.keterangan",
        (id_node, zona, f"Node uji {i} di Blok {zona}", 40 + (i % 60)),
    )
    tambah += cur.rowcount
con.commit()
jumlah = con.execute("SELECT count(*) FROM node").fetchone()[0]
print(f"node siap: total={jumlah}, ditambahkan={tambah}, target={JUMLAH}")
con.close()
