#!/usr/bin/env bash
# Audit keamanan gateway-tani sebelum/sesudah hardening TBP-2.
# Dijalankan DI DALAM VM dari /opt/proyek: sudo bash scripts/audit_keamanan.sh [keluaran]
set -u
cd /opt/proyek
OUT="${1:-bukti-tbp2/keamanan.txt}"
mkdir -p "$(dirname "$OUT")"
exec > >(tee "$OUT") 2>&1

judul() { printf '\n=== %s ===\n' "$1"; }
perintah() { printf '\n$ %s\n' "$*"; }

judul "IDENTITAS"
perintah hostname; hostname
perintah date -Is; date -Is
perintah sudo docker compose ps; sudo docker compose ps

judul "PORT DAN PROSES"
perintah sudo ss -tulpn; sudo ss -tulpn

judul "KONFIGURASI MQTT"
perintah "grep direktif keamanan mosquitto.conf"
sudo docker compose exec -T broker sh -c \
  'grep -E "^(listener|allow_anonymous|password_file|acl_file|cafile|certfile|keyfile|tls_version|require_certificate|per_listener_settings)" /mosquitto/config/mosquitto.conf || true'

judul "PUBLISH TANPA KREDENSIAL"
if sudo docker compose exec -T broker mosquitto_pub -h 127.0.0.1 -p 1883 \
    -t tani/sensor/AUDIT -m '{"node":"N01","suhu":30,"kelembapan_udara":60,"kelembapan_tanah":40,"cahaya":1000}' 2>&1; then
  echo "HASIL: publish anonim BERHASIL"
else
  echo "HASIL: publish anonim GAGAL"
fi

judul "SUBSCRIBE TANPA KREDENSIAL"
if timeout 8 sudo docker compose exec -T broker mosquitto_sub -h 127.0.0.1 -p 1883 \
    -t 'tani/sensor/#' -C 1 -W 5 2>&1; then
  echo "HASIL: subscribe anonim BERHASIL"
else
  echo "HASIL: subscribe anonim GAGAL"
fi

judul "TLS 8883"
sudo docker compose exec -T api python - <<'PY'
import socket
try:
    s = socket.create_connection(("broker", 8883), 2)
    print("HASIL: port 8883 terbuka")
    s.close()
except OSError as e:
    print("HASIL: port 8883 tidak terbuka:", e)
PY

judul "AKSES SAH TLS + KREDENSIAL"
perintah "mosquitto_sub sebagai logger lewat TLS 8883"
if timeout 10 sudo docker compose exec -T broker sh -c \
    'mosquitto_sub -h 127.0.0.1 -p 8883 --cafile /run/secrets/ca_crt -u logger -P "$(cat /run/secrets/logger_pass)" -t "tani/sensor/#" -C 1 -W 6' 2>&1; then
  echo "HASIL: akses sah BERHASIL"
else
  echo "HASIL: akses sah GAGAL"
fi
perintah "password salah harus ditolak"
if timeout 8 sudo docker compose exec -T broker sh -c \
    'mosquitto_sub -h 127.0.0.1 -p 8883 --cafile /run/secrets/ca_crt -u logger -P salah -t "tani/sensor/#" -C 1 -W 3' 2>&1; then
  echo "HASIL: password salah BERHASIL (tidak diharapkan)"
else
  echo "HASIL: password salah DITOLAK"
fi

judul "DASHBOARD TANPA AUTENTIKASI"
perintah "curl / dan /api/status tanpa kredensial"
curl -s -o /dev/null -w 'GET / -> HTTP %{http_code}\n' http://localhost:8080/
curl -s -o /dev/null -w 'GET /api/status -> HTTP %{http_code}\n' http://localhost:8080/api/status
perintah "curl dengan kredensial dashboard"
curl -s -u 'tani:tani-demo-2026' -o /dev/null -w 'GET / (auth) -> HTTP %{http_code}\n' http://localhost:8080/
curl -s -u 'tani:tani-demo-2026' -o /dev/null -w 'GET /api/status (auth) -> HTTP %{http_code}\n' http://localhost:8080/api/status

judul "IDENTITAS DAN CAP CONTAINER"
for c in tani-broker tani-api tani-dashboard tani-logger tani-sensor; do
  sudo docker inspect "$c" --format \
    '{{.Name}} User={{.Config.User}} Readonly={{.HostConfig.ReadonlyRootfs}} CapDrop={{.HostConfig.CapDrop}} SecurityOpt={{.HostConfig.SecurityOpt}}'
done
perintah "docker top tani-dashboard"
sudo docker top tani-dashboard -o pid,user,comm 2>&1 | head -6

judul "KONFIGURASI SSH"
perintah "sshd -T"
sudo sshd -T 2>&1 | grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|pubkeyauthentication|x11forwarding|allowtcpforwarding|maxauthtries|clientaliveinterval)'

judul "FIREWALL"
perintah "ufw status verbose"
if command -v ufw >/dev/null; then sudo ufw status verbose 2>&1; else echo "ufw tidak terpasang"; fi
perintah "iptables -S"
sudo iptables -S 2>&1 | head -20

judul "GROUP DOCKER"
perintah "id dendy"; id dendy

judul "PEMBARUAN"
perintah "unattended-upgrades"
systemctl is-enabled unattended-upgrades 2>&1
systemctl is-active unattended-upgrades 2>&1
perintah "jumlah paket upgradable"
apt list --upgradable 2>/dev/null | tail -n +2 | wc -l

judul "BATAS LOG DAN CAP DI COMPOSE"
sudo docker compose config 2>/dev/null | grep -E 'logging|max-size|max-file|cap_drop|security_opt|read_only' || echo "tidak ada logging/cap_drop"

judul "SELESAI"
date -Is
