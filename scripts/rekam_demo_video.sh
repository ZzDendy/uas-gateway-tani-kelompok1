#!/usr/bin/env bash
# Demo terminal untuk video TBP-2. Dijalankan DI DALAM VM dari /opt/proyek.
# Hanya perintah baca dan aman: tidak menghapus container, volume, atau data.
# Pemakaian: bash scripts/rekam_demo_video.sh | tee bukti-tbp2/demo-video.txt
set -uo pipefail

jeda() { sleep "${1:-2}"; }
perintah() { printf '\n$ %s\n' "$1"; }

# Kata sandi dashboard tidak pernah dicetak ke layar; nilainya dari variabel.
: "${DASH_PASS:=tani-demo-2026}"

printf '=== DEMO VIDEO TBP-2 (AMAN, TANPA HAPUS DATA) ===\n'
jeda 1
perintah 'hostname'; hostname; jeda 2
perintah 'date -Is'; date -Is; jeda 2
perintah 'uname -r'; uname -r; jeda 2
perintah 'nproc; free -m | head -2'; nproc; free -m | head -2; jeda 3

perintah 'sudo docker compose ps'; sudo docker compose ps; jeda 5
perintah 'sudo docker compose ps --format "table {{.Name}}\t{{.Image}}\t{{.Status}}"'
sudo docker compose ps --format 'table {{.Name}}\t{{.Image}}\t{{.Status}}'; jeda 4

perintah 'sudo docker inspect --format "{{.Name}} user={{.Config.User}} read_only={{.HostConfig.ReadonlyRootfs}} cap_drop={{.HostConfig.CapDrop}}" $(sudo docker compose ps -q | head -5)'
sudo docker inspect --format '{{.Name}} user={{.Config.User}} read_only={{.HostConfig.ReadonlyRootfs}} cap_drop={{.HostConfig.CapDrop}}' $(sudo docker compose ps -q | head -5); jeda 5

perintah 'curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8080/'
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/; jeda 1
perintah 'curl -s -u "tani:$DASH_PASS" -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8080/'
curl -s -u "tani:$DASH_PASS" -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/; jeda 3

perintah "sudo docker compose exec -T api python -c \"import sqlite3; d=sqlite3.connect('/data/tani.db'); print('pembacaan:', d.execute('select count(*) from pembacaan').fetchone()[0]); print('journal:', d.execute('pragma journal_mode').fetchone()[0])\""
sudo docker compose exec -T api python -c "import sqlite3; d=sqlite3.connect('/data/tani.db'); print('pembacaan:', d.execute('select count(*) from pembacaan').fetchone()[0]); print('journal:', d.execute('pragma journal_mode').fetchone()[0])"; jeda 4

perintah "sudo docker compose exec -T api python -c \"import urllib.request,json; m=json.load(urllib.request.urlopen('http://127.0.0.1:5000/api/metrics')); print({k:m[k] for k in ('journal_mode','synchronous')})\""
sudo docker compose exec -T api python -c "import urllib.request,json; m=json.load(urllib.request.urlopen('http://127.0.0.1:5000/api/metrics')); print({k:m[k] for k in ('journal_mode','synchronous')})"; jeda 4

perintah 'sudo docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}" | head -7'
sudo docker stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}' | head -7; jeda 4

perintah 'sudo docker volume ls | grep gateway-tani'
sudo docker volume ls | grep gateway-tani; jeda 3

perintah 'df -hT /var/lib/docker | tail -1'
df -hT /var/lib/docker | tail -1; jeda 2

perintah 'sudo ufw status | head -6'
sudo ufw status | head -6; jeda 3

perintah "timeout -s INT 5 sudo bpftrace -e 'tracepoint:syscalls:sys_enter_write { @[comm] = count(); }'"
timeout -s INT 5 sudo bpftrace -e 'tracepoint:syscalls:sys_enter_write { @[comm] = count(); }'; jeda 2

printf '\n=== SELESAI ===\n'; date -Is
