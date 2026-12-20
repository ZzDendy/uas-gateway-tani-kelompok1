#!/usr/bin/env bash
# Uji persistensi volume setelah container/network dibuat ulang tanpa -v.
set -euo pipefail
OUT=bukti-tbp2/persistensi.txt
mkdir -p bukti-tbp2
cd /opt/proyek || exit 1
exec > >(tee "$OUT") 2>&1

hitung_db() {
  sudo docker compose exec -T api python -c \
    'import sqlite3; print(sqlite3.connect("/data/tani.db").execute("select count(*) from pembacaan").fetchone()[0])' \
    | tr -d '\r' | tail -1
}

printf '=== UJI PERSISTENSI VOLUME ===\n'
hostname; date -Is
N0=$(hitung_db)
printf 'baris_sebelum_down=%s\n' "$N0"
printf '\n=== docker compose down (tanpa -v) ===\n'
sudo docker compose down
printf '\n=== docker compose up -d ===\n'
sudo docker compose up -d --no-build
SEHAT=""
for _ in $(seq 1 90); do
  SEHAT=$(sudo docker inspect -f '{{.State.Health.Status}}' tani-api 2>/dev/null || echo mulai)
  [ "$SEHAT" = "healthy" ] && break
  sleep 1
done
printf 'health_api=%s\n' "$SEHAT"
N1=$(hitung_db)
printf 'baris_setelah_up=%s selisih=%s\n' "$N1" "$((N1 - N0))"
printf '\n=== VOLUME DAN STATUS ===\n'
sudo docker volume ls --format '{{.Name}}'
sudo docker compose ps --format 'table {{.Name}}\t{{.Status}}\t{{.Ports}}'
printf '\n=== AUTH DASHBOARD ===\n'
printf 'tanpa_auth='; curl -s -o /dev/null -w '%{http_code}\n' http://localhost:8080/
printf 'dengan_auth='; curl -s -u 'tani:tani-demo-2026' -o /dev/null -w '%{http_code}\n' http://localhost:8080/
printf '\n=== METRIK API ===\n'
sudo docker compose exec -T api python -c 'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:5000/api/metrics", timeout=3).read().decode())'
printf '\n=== LOG SENSOR DAN LOGGER ===\n'
sudo docker logs --tail 3 tani-sensor 2>&1 || true
sudo docker compose exec -T logger python -c 'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:9100/metrics", timeout=3).read().decode())'
printf '\n=== SELESAI ===\n'; date -Is
