#!/usr/bin/env bash
# Merekam konfigurasi dan ukuran log setelah optimasi. Jalankan sebagai root di VM.
set -u
OUT=/opt/proyek/bukti-tbp2/log-disk.txt
mkdir -p /opt/proyek/bukti-tbp2
cd /opt/proyek || exit 1
exec > >(tee "$OUT") 2>&1

baris() { printf '\n=== %s ===\n' "$*"; }
perintah() { printf '\n$ %s\n' "$*"; }

baris "IDENTITAS"
perintah hostname; hostname
perintah date -Is; date -Is

baris "KONFIGURASI LOG CONTAINER"
for s in broker api dashboard logger sensor; do
  c=$(sudo docker compose ps -q "$s")
  [ -n "$c" ] || continue
  perintah "docker inspect log config ($s)"
  sudo docker inspect -f 'Name={{.Name}} LogType={{.HostConfig.LogConfig.Type}} MaxSize={{index .HostConfig.LogConfig.Config "max-size"}} MaxFile={{index .HostConfig.LogConfig.Config "max-file"}} LogPath={{.LogPath}}' "$c"
  lp=$(sudo docker inspect -f '{{.LogPath}}' "$c")
  if [ -n "$lp" ] && [ -e "$lp" ]; then stat -c 'ukuran_log=%s byte path=%n' "$lp"; else echo 'LogPath tidak ada (tmpfs/none)'; fi
done

baris "LOG APLIKASI DI TMPFS"
perintah "docker compose exec api ls -l /tmp/tani"
sudo docker compose exec -T api sh -c 'ls -l /tmp/tani 2>/dev/null || true; wc -c /tmp/tani/* 2>/dev/null || true'
perintah "docker compose exec logger ls -l /tmp/tani"
sudo docker compose exec -T logger sh -c 'ls -l /tmp/tani 2>/dev/null || true; wc -c /tmp/tani/* 2>/dev/null || true'

baris "METRIK APLIKASI"
perintah "GET /api/metrics"
sudo docker compose exec -T api python -c 'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:5000/api/metrics", timeout=3).read().decode())'
perintah "GET logger /metrics"
sudo docker compose exec -T logger python -c 'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:9100/metrics", timeout=3).read().decode())'

baris "STATISTIK CONTAINER"
perintah "docker stats --no-stream"
sudo docker stats --no-stream --format '{{.Name}}|{{.CPUPerc}}|{{.MemUsage}}|{{.MemPerc}}|{{.PIDs}}'

baris "SELESAI"
date -Is
