#!/usr/bin/env bash
# Bukti integrasi awal TBP-1. Dijalankan DI DALAM VM uas-gateway,
# dari /opt/proyek, setelah `docker compose up -d --build`.
# Setiap berkas bukti memuat perintah, keluaran, hostname, dan tanggal.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
mkdir -p bukti
D="docker compose"
catat() { printf '\n$ %s\n' "$*"; }

{
  catat "hostname";            hostname
  catat "date -Is";            date -Is
  catat "head -2 /etc/os-release"; head -2 /etc/os-release
  catat "uname -r";            uname -r
  catat "nproc";               nproc
  catat "free -h";             free -h
  catat "docker --version";    docker --version
  catat "docker compose version"; docker compose version
} > bukti/01-host.txt 2>&1

{
  catat "docker compose ps"; $D ps
  catat "docker compose ps -a"; $D ps -a
} > bukti/02-compose-ps.txt 2>&1

{
  catat 'docker compose ps --format "table {{.Name}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"'
  $D ps --format "table {{.Name}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
} > bukti/02b-compose-ps-ringkas.txt 2>&1

{
  catat "docker stats --no-stream"; \
    docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}\t{{.PIDs}}"
  catat "docker images --format 'table {{.Repository}}\t{{.Tag}}\t{{.Size}}'"; \
    docker images --format 'table {{.Repository}}\t{{.Tag}}\t{{.Size}}' | grep -E 'REPOSITORY|gateway-tani|mosquitto|nginx|python'
} > bukti/03-docker-stats.txt 2>&1

{
  catat "df -hT"; df -hT
  catat "df -hT /var/lib/docker"; df -hT /var/lib/docker
  catat "docker volume ls"; docker volume ls
  catat "docker volume inspect gateway-tani_tani-data --format '{{.Mountpoint}}'"; \
    docker volume inspect gateway-tani_tani-data --format '{{.Mountpoint}}'
  catat "findmnt -no SOURCE,FSTYPE,SIZE,USED,AVAIL,TARGET -T /var/lib/docker/volumes/gateway-tani_tani-data/_data"; \
    findmnt -no SOURCE,FSTYPE,SIZE,USED,AVAIL,TARGET -T /var/lib/docker/volumes/gateway-tani_tani-data/_data
  catat "ls -l /var/lib/docker/volumes/gateway-tani_tani-data/_data"; \
    sudo ls -l /var/lib/docker/volumes/gateway-tani_tani-data/_data 2>/dev/null || ls -l /var/lib/docker/volumes/gateway-tani_tani-data/_data
} > bukti/04-penyimpanan.txt 2>&1

{
  catat "curl -s http://localhost:8080/api/status"; curl -s http://localhost:8080/api/status
  printf '\n'
  catat "curl -s 'http://localhost:8080/api/node' | python3 -m json.tool | head -30"; \
    curl -s 'http://localhost:8080/api/node' | python3 -m json.tool | head -30
  printf '\n'
  catat "curl -sI http://localhost:8080/ | head -5"; curl -sI http://localhost:8080/ | head -5
  catat "curl -s http://localhost:8080/ | grep -o '<title>[^<]*</title>'"; \
    curl -s http://localhost:8080/ | grep -o '<title>[^<]*</title>'
} > bukti/05-api.txt 2>&1

{
  catat "docker compose exec -T broker mosquitto_sub -t 'tani/sensor/#' -C 3 -W 15"; \
    $D exec -T broker mosquitto_sub -t 'tani/sensor/#' -C 3 -W 15
  catat "docker compose logs --tail=6 sensor"; $D logs --tail=6 sensor
  catat "docker compose logs --tail=6 logger"; $D logs --tail=6 logger
} > bukti/06-mqtt.txt 2>&1

hitung() {
  $D exec -T api python -c "import sqlite3; c=sqlite3.connect('/data/tani.db'); print(c.execute('select count(*) from pembacaan').fetchone()[0])" 2>/dev/null | tr -d '\r'
}
{
  catat "jumlah baris tabel pembacaan sebelum"; sebelum=$(hitung); echo "$sebelum"
  catat "tunggu 30 detik (12 node x 2 detik)"; sleep 30
  catat "jumlah baris tabel pembacaan sesudah"; sesudah=$(hitung); echo "$sesudah"
  catat "selisih"; echo "$((sesudah - sebelum)) baris dalam 30 detik"
  catat "docker compose logs --tail=4 logger"; $D logs --tail=4 logger
} > bukti/07-aliran-data.txt 2>&1

{
  catat "docker compose config"; $D config
} > bukti/08-compose-config.txt 2>&1

{
  catat "batas cgroup v2 tiap container (memory.max, cpu.max)"
  for c in $(docker ps -q); do
    id=$(docker inspect -f '{{.Id}}' "$c")
    nama=$(docker inspect -f '{{.Name}}' "$c" | tr -d '/')
    dir="/sys/fs/cgroup/system.slice/docker-$id.scope"
    printf '%-16s memory.max=%-10s cpu.max=%s\n' "$nama" "$(cat "$dir/memory.max" 2>/dev/null || echo '?')" "$(cat "$dir/cpu.max" 2>/dev/null || echo '?')"
  done
} > bukti/09-cgroup.txt 2>&1

{
  echo "RINGKASAN BUKTI TBP-1"
  echo "host : $(hostname)"
  echo "waktu: $(date -Is)"
  echo "container jalan: $(docker ps --format '{{.Names}}' | wc -l)"
  echo "container: $(docker ps --format '{{.Names}}' | sort | tr '\n' ' ')"
  echo "baris pembacaan: $(hitung)"
  echo "selisih 30 detik: $(awk '/^[0-9]+ baris/ {print $1}' bukti/07-aliran-data.txt 2>/dev/null)"
  echo "berkas bukti: $(ls bukti/*.txt | wc -l)"
} > bukti/00-ringkasan.txt 2>&1

echo "--- bukti selesai ---"
cat bukti/00-ringkasan.txt
