#!/usr/bin/env python3
"""Backup logis SQLite dengan API backup (aman saat basis data dipakai).

Pemakaian: python backup_db.py <sumber> <tujuan>
"""
import hashlib
import os
import sqlite3
import sys
import time

SUMBER = sys.argv[1] if len(sys.argv) > 1 else "/data/tani.db"
TUJUAN = sys.argv[2] if len(sys.argv) > 2 else "/backup/tani.db"
os.makedirs(os.path.dirname(os.path.abspath(TUJUAN)), exist_ok=True)

mulai = time.monotonic()
src = sqlite3.connect(SUMBER, timeout=30)
dst = sqlite3.connect(TUJUAN)
with dst:
    src.backup(dst)
baris = dst.execute("SELECT count(*) FROM pembacaan").fetchone()[0]
dst.execute("PRAGMA wal_checkpoint(TRUNCATE)")
dst.close()
src.close()

with open(TUJUAN, "rb") as f:
    sha = hashlib.sha256(f.read()).hexdigest()
print(f"backup={TUJUAN}")
print(f"ukuran={os.path.getsize(TUJUAN)} byte")
print(f"baris_pembacaan={baris}")
print(f"sha256={sha}")
print(f"durasi={time.monotonic() - mulai:.3f} detik")
