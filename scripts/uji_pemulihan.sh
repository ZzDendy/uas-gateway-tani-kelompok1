#!/usr/bin/env bash
# Uji pemulihan basis data TBP-2: backup saat berjalan, simulasi kerusakan,
# restore, lalu catat RTO/RPO. Dijalankan DI DALAM VM dari /opt/proyek.
# Pemakaian: sudo bash scripts/uji_pemulihan.sh <nomor_uji> [detik_data_baru]
set -euo pipefail

UJI="${1:?nomor uji}"
JEDA="${2:-30}"
OUT="bukti-tbp2/pemulihan-${UJI}.txt"
mkdir -p bukti-tbp2
exec > >(tee "$OUT") 2>&1

hitung_db() {
  sudo docker compose exec -T api python -c \
    'import sqlite3; print(sqlite3.connect("/data/tani.db").execute("select count(*) from pembacaan").fetchone()[0])' \
    | tr -d '\r' | tail -1
}
sekarang() { date +%s.%N; }
selisih() { awk -v a="$1" -v b="$2" 'BEGIN { printf "%.3f", a - b }'; }

TRIAL="$(date +%Y%m%d-%H%M%S)-u${UJI}"
NAMA="tani-backup-${TRIAL}.db"

printf '=== UJI PEMULIHAN %s ===\n' "$UJI"
hostname; date -Is
sudo docker compose start broker api dashboard >/dev/null 2>&1 || true
sudo docker compose start logger >/dev/null 2>&1 || true
sleep 2
sudo docker compose start sensor >/dev/null 2>&1 || true
sleep 4
sudo docker compose ps --format 'table {{.Name}}\t{{.Status}}'

N0=$(hitung_db)
printf '\nbaris_sebelum_backup=%s\n' "$N0"
T_BACKUP_START=$(sekarang)
sudo docker compose exec -T api python /app/backup_db.py /data/tani.db "/backup/${NAMA}" | tee /tmp/tbp2-backup-${UJI}.out
T_BACKUP_END=$(sekarang)
N_BACKUP=$(sed -n 's/^baris_pembacaan=//p' /tmp/tbp2-backup-${UJI}.out)
SHA_BACKUP=$(sed -n 's/^sha256=//p' /tmp/tbp2-backup-${UJI}.out)
printf 'backup_selesai=%s durasi_backup=%s\n' "$N_BACKUP" "$(selisih "$T_BACKUP_END" "$T_BACKUP_START")"

printf '\nmenunggu %s detik data baru setelah backup...\n' "$JEDA"
sleep "$JEDA"
sudo docker compose stop sensor >/dev/null 2>&1 || true
sleep 2
sudo docker compose stop logger >/dev/null 2>&1 || true
N1=$(hitung_db)
printf 'baris_sebelum_kerusakan=%s\n' "$N1"
printf 'baris_baru_setelah_backup=%s\n' "$((N1 - N_BACKUP))"

T_FAIL=$(sekarang)
printf '\n=== SIMULASI KERUSAKAN: hentikan api, timpa tani.db dengan 4096 byte acak ===\n'
sudo docker compose stop api >/dev/null 2>&1 || true
sudo docker compose run --rm --no-deps api sh -c \
  'head -c 4096 /dev/urandom > /data/tani.db; rm -f /data/tani.db-wal /data/tani.db-shm; ls -l /data/tani.db'

T_RESTORE_START=$(sekarang)
printf '\n=== RESTORE dari /backup/%s ===\n' "$NAMA"
sudo docker compose run --rm --no-deps api sh -c \
  "cp /backup/${NAMA} /data/tani.db && rm -f /data/tani.db-wal /data/tani.db-shm && echo restore-selesai"
sudo docker compose up -d api >/dev/null
SEHAT=""
for _ in $(seq 1 60); do
  SEHAT=$(sudo docker inspect -f '{{.State.Health.Status}}' tani-api 2>/dev/null || echo mulai)
  [ "$SEHAT" = "healthy" ] && break
  sleep 0.5
done
KODE=$(curl -s -u 'tani:tani-demo-2026' -o /dev/null -w '%{http_code}' http://localhost:8080/api/status || true)
N_RESTORE=$(hitung_db)
T_OK=$(sekarang)
SHA_RESTORE=$(sudo docker compose exec -T api python -c \
  'import hashlib; print(hashlib.sha256(open("/data/tani.db","rb").read()).hexdigest())' | tr -d '\r' | tail -1)

printf '\n=== HASIL PEMULIHAN %s ===\n' "$UJI"
printf 'health_api=%s http_api=%s\n' "$SEHAT" "$KODE"
printf 'baris_hasil_restore=%s baris_backup=%s cocok=%s\n' "$N_RESTORE" "$N_BACKUP" "$([ "$N_RESTORE" = "$N_BACKUP" ] && echo ya || echo TIDAK)"
printf 'sha256_backup=%s\nsha256_restore=%s\nsha256_cocok=%s\n' "$SHA_BACKUP" "$SHA_RESTORE" "$([ "$SHA_BACKUP" = "$SHA_RESTORE" ] && echo ya || echo TIDAK)"
printf 't_backup_selesai=%s t_gagal=%s t_restore_mulai=%s t_pulih=%s\n' "$T_BACKUP_END" "$T_FAIL" "$T_RESTORE_START" "$T_OK"
printf 'RPO_detik=%s (data sejak backup yang hilang: %s baris)\n' "$(selisih "$T_FAIL" "$T_BACKUP_END")" "$((N1 - N_BACKUP))"
printf 'RTO_detik=%s (dari gangguan sampai API sehat + data terverifikasi)\n' "$(selisih "$T_OK" "$T_FAIL")"
printf 'durasi_copy_restore_detik=%s\n' "$(selisih "$T_OK" "$T_RESTORE_START")"

sudo docker compose start logger >/dev/null
sleep 2
sudo docker compose start sensor >/dev/null
sleep 5
N_AKHIR=$(hitung_db)
printf '\nbaris_setelah_layanan_dinyalakan_lagi=%s (bertambah %s)\n' "$N_AKHIR" "$((N_AKHIR - N_RESTORE))"
sudo docker compose ps --format 'table {{.Name}}\t{{.Status}}'
printf '\n=== SELESAI ===\n'; date -Is
