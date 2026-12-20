#!/usr/bin/env bash
# Uji beban 50 node untuk TBP-2. Dijalankan DI DALAM VM dari /opt/proyek.
# Pemakaian: sudo bash scripts/uji_kinerja.sh <label> <ulangan> [node] [detik] [interval]
set -euo pipefail

LABEL="${1:?label baseline/optimasi}"
REP="${2:?nomor ulangan}"
NODES="${3:-50}"
DETIK="${4:-60}"
INTERVAL="${5:-1}"
MODE="${6:-tls}"
OUT="bukti-tbp2/kinerja-${LABEL}-${REP}.txt"
SAMP="bukti-tbp2/.samp-${LABEL}-${REP}.txt"
LOG="bukti-tbp2/.log-${LABEL}-${REP}.txt"
LAT="bukti-tbp2/.lat-${LABEL}-${REP}.txt"
mkdir -p bukti-tbp2
exec > >(tee "$OUT") 2>&1

catat() { printf '\n$ %s\n' "$*"; "$@"; }
hitung_db() {
  sudo docker compose exec -T api python -c \
    'import sqlite3; print(sqlite3.connect("/data/tani.db").execute("select count(*) from pembacaan").fetchone()[0])' \
    | tr -d '\r' | tail -1
}
metrik_logger() {
  sudo docker compose exec -T logger python -c \
    'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:9100/metrics", timeout=3).read().decode())' \
    | tr -d '\r'
}
nilai_metrik() {
  metrik_logger | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["terima"], d["simpan"], d["gagal"])'
}
metrik_api() {
  sudo docker compose exec -T api python -c \
    'import urllib.request; print(urllib.request.urlopen("http://127.0.0.1:5000/api/metrics", timeout=3).read().decode())' \
    | tr -d '\r'
}
disk_written() {
  awk -v d="$DISK_DEV" '$3==d {print $10}' /proc/diskstats
}

DISK_DEV=$(lsblk -ndo NAME,TYPE | awk '$2=="disk" {print $1; exit}')
[ -n "$DISK_DEV" ] || { echo "disk tidak terdeteksi"; exit 1; }

# mode tls: klien beban masuk lewat listener 8883 dengan CA dan kredensial sensor.
# mode plain: dipakai untuk bukti baseline sebelum hardening (listener 1883).
if [ "$MODE" = "tls" ]; then
  TLS_ARGS=(
    --mount "type=bind,source=/opt/proyek/conf/certs/ca.crt,target=/run/secrets/ca_crt,readonly"
    --mount "type=bind,source=/opt/proyek/conf/mqtt/sensor.pass,target=/run/secrets/sensor_pass,readonly"
    -e MQTT_PORT=8883 -e MQTT_TLS=1 -e MQTT_CA=/run/secrets/ca_crt
    -e MQTT_USER=sensor -e MQTT_PASS_FILE=/run/secrets/sensor_pass
  )
  AUTH_ARGS=(-u 'tani:tani-demo-2026')
else
  TLS_ARGS=(-e MQTT_PORT=1883)
  AUTH_ARGS=()
fi

printf '=== UJI KINERJA %s ulangan %s ===\n' "$LABEL" "$REP"
hostname; date -Is
printf 'node=%s interval=%ss durasi_ukur=%ss disk=%s mode=%s\n' "$NODES" "$INTERVAL" "$DETIK" "$DISK_DEV" "$MODE"

sudo docker compose stop sensor >/dev/null 2>&1 || true
sleep 3
sudo docker rm -f sensor-load >/dev/null 2>&1 || true
sudo docker compose up -d --no-build api broker logger dashboard >/dev/null
for _ in $(seq 1 30); do
  sehat=$(sudo docker compose ps --format '{{.Name}} {{.Health}}' | grep -c healthy || true)
  [ "$sehat" -ge 3 ] && break
  sleep 2
done
catat sudo docker compose ps --format 'table {{.Name}}\t{{.Status}}\t{{.Ports}}'
catat sudo docker compose exec -T api python /app/siapkan_node.py "$NODES"

sudo docker run -d --name sensor-load --network gateway-tani_default \
  --cpus 0.25 --memory 64m --memory-swap 64m --read-only --tmpfs /tmp:size=8m \
  "${TLS_ARGS[@]}" -e MQTT_HOST=broker -e NODE_COUNT="$NODES" -e INTERVAL="$INTERVAL" \
  -e DURASI="$((DETIK + 5))" -e TZ=Asia/Jakarta gateway-tani-sensor:1 >/dev/null
sleep 5

DB0=$(hitung_db); M0=$(nilai_metrik); D0=$(disk_written); API_M0=$(metrik_api)
T0=$(date +%s.%N)
: > "$SAMP"
# Sampel tiap 5 detik pada jadwal tetap; pengambilan terakhir di sekitar detik ke-50,
# sehingga uji latensi dan penantian container selesai tetap berada di dalam beban.
for i in $(seq 0 10); do
  target=$(awk -v t="$T0" -v i="$i" 'BEGIN { printf "%.3f", t + i * 5 }')
  now=$(date +%s.%N)
  tidur=$(awk -v a="$target" -v b="$now" 'BEGIN { d = a - b; if (d > 0) printf "%.3f", d; else printf "0" }')
  sleep "$tidur"
  sudo docker stats --no-stream --format '{{.Name}}|{{.CPUPerc}}|{{.MemUsage}}|{{.MemPerc}}|{{.PIDs}}' >> "$SAMP"
done

: > "$LAT"
for _ in $(seq 1 10); do
  curl -s "${AUTH_ARGS[@]}" -o /dev/null -w '/api/status %{http_code} %{time_total}\n' http://localhost:8080/api/status >> "$LAT"
done
for _ in $(seq 1 10); do
  curl -s "${AUTH_ARGS[@]}" -o /dev/null -w '/api/data %{http_code} %{time_total}\n' 'http://localhost:8080/api/data?node=N01&limit=20' >> "$LAT"
done

timeout 25 sudo docker wait sensor-load >/dev/null 2>&1 || true
T1=$(date -d "$(sudo docker inspect -f '{{.State.FinishedAt}}' sensor-load)" +%s.%N)
sudo docker logs sensor-load > "$LOG" 2>&1 || true
sudo docker rm -f sensor-load >/dev/null 2>&1 || true
sleep 3
DB1=$(hitung_db); M1=$(nilai_metrik); D1=$(disk_written); API_M1=$(metrik_api)

printf '\n=== RINGKASAN %s ulangan %s ===\n' "$LABEL" "$REP"
printf 'db_awal=%s db_akhir=%s\n' "$DB0" "$DB1"
printf 'logger_awal=%s\nlogger_akhir=%s\n' "$M0" "$M1"
printf 'api_metrics_awal=%s\napi_metrics_akhir=%s\n' "$API_M0" "$API_M1"
printf 'disk_sectors_awal=%s disk_sectors_akhir=%s\n' "$D0" "$D1"
printf 't0=%s t1=%s\n' "$T0" "$T1"
printf '\n=== LOG SENSOR BEBAN ===\n'; tail -5 "$LOG"
printf '\n=== SAMPEL DOCKER STATS ===\n'
python3 - "$SAMP" <<'PY'
import sys
from collections import defaultdict

def ke_mib(s):
    s = s.strip().split('/')[0].strip()
    for satuan, faktor in (("GiB", 1024), ("MiB", 1), ("KiB", 1 / 1024), ("B", 1 / 1048576)):
        if s.endswith(satuan):
            return float(s[:-len(satuan)].strip()) * faktor
    return 0.0

data = defaultdict(lambda: {"cpu": [], "mem": [], "pids": []})
for baris in open(sys.argv[1]):
    bagian = baris.strip().split("|")
    if len(bagian) != 5:
        continue
    nama, cpu, mem, _, pids = bagian
    data[nama]["cpu"].append(float(cpu.strip().rstrip("%")))
    data[nama]["mem"].append(ke_mib(mem))
    data[nama]["pids"].append(int(pids))
for nama in sorted(data):
    d = data[nama]
    print(f"{nama}: sampel={len(d['cpu'])} cpu_rata={sum(d['cpu'])/len(d['cpu']):.2f}% "
          f"mem_maks={max(d['mem']):.2f}MiB pids_maks={max(d['pids'])}")
PY
printf '\n=== LATENSI HTTP (10x masing-masing) ===\n'
cat "$LAT"
awk '{s+=$3; n++; if ($3>m) m=$3} END {if(n) printf "rata_rata=%.4fs maks=%.4fs n=%d\n", s/n, m, n}' "$LAT"
printf '\n=== SELESAI ===\n'; date -Is
# Setelah beban selesai, hidupkan kembali sensor reguler (bukan bagian pengukuran).
sudo docker compose up -d --no-build sensor >/dev/null 2>&1 || true
