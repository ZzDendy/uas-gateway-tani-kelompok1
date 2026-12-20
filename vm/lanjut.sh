#!/usr/bin/env bash
# Lanjutan provisioning: tunggu cloud-init, salin proyek ke VM, jalankan stack,
# tarik bukti. Dipisah dari provision.sh agar bisa dijalankan ulang tanpa
# membangun ulang disk VM.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VM="$ROOT/vm"
SSH=(ssh -i "$VM/id_ed25519" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=5 -p 2223 dendy@127.0.0.1)
SCP=(scp -i "$VM/id_ed25519" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -P 2223)
catat() { printf '\n$ %s\n' "$*"; }

catat "tunggu cloud-init selesai"
"${SSH[@]}" 'sudo cloud-init status --wait' || true
"${SSH[@]}" 'ls -l /var/tmp/provision-siap; docker --version; docker compose version; hostname'

catat "salin folder proyek ke /opt/proyek"
tar -C "$ROOT" -czf - --exclude=./vm --exclude=./bukti --exclude=./dokumen --exclude=./notulen . \
  | "${SSH[@]}" 'sudo mkdir -p /opt/proyek && sudo tar -C /opt/proyek -xzf - && sudo chown -R dendy:dendy /opt/proyek && find /opt/proyek -maxdepth 2 | sort | head -40'

catat "docker compose up -d --build"
"${SSH[@]}" 'cd /opt/proyek && sudo docker compose up -d --build' 2>&1 | tail -40

catat "status container"
"${SSH[@]}" 'cd /opt/proyek && sudo docker compose ps -a'
