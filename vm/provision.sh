#!/usr/bin/env bash
# Bangun VM Debian 12 (QEMU/KVM) untuk proyek UAS, pasang Docker + Compose,
# salin folder proyek, jalankan stack, dan tarik bukti integrasi ke host.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VM="$ROOT/vm"
DASAR="$HOME/.cache/tk5/debian-12-genericcloud-amd64.qcow2"
GAMBAR="$VM/uas-gateway.qcow2"
SEED_PORT=8010
SSH_PORT=2223
HTTP_PORT=28081

SSH=(ssh -i "$VM/id_ed25519" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null
     -o LogLevel=ERROR -o ConnectTimeout=5 -p "$SSH_PORT" dendy@127.0.0.1)
SCP=(scp -i "$VM/id_ed25519" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null
     -o LogLevel=ERROR -P "$SSH_PORT")

catat() { printf '\n$ %s\n' "$*"; }

catat "cek bahan"
[ -f "$DASAR" ] || { echo "image dasar tidak ada: $DASAR"; exit 1; }
ls -lh "$DASAR" | awk '{print "  image dasar:", $5, $9}'

catat "buat kunci ssh"
[ -f "$VM/id_ed25519" ] || ssh-keygen -t ed25519 -N '' -f "$VM/id_ed25519" -C uas-gateway -q
PUB=$(cat "$VM/id_ed25519.pub")

catat "tulis seed cloud-init"
mkdir -p "$VM/seed"
cat > "$VM/seed/meta-data" <<META
instance-id: uas-gateway
local-hostname: uas-gateway
META
cat > "$VM/seed/user-data" <<USERDATA
#cloud-config
hostname: uas-gateway
manage_etc_hosts: true
users:
  - name: dendy
    groups: [sudo]
    shell: /bin/bash
    sudo: "ALL=(ALL) NOPASSWD:ALL"
    ssh_authorized_keys:
      - $PUB
package_update: true
packages:
  - ca-certificates
  - curl
  - gnupg
  - python3
write_files:
  - path: /usr/local/sbin/install-docker.sh
    permissions: '0755'
    content: |
      #!/bin/bash
      set -eux
      install -m 0755 -d /etc/apt/keyrings
      curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
      chmod a+r /etc/apt/keyrings/docker.asc
      echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian bookworm stable" > /etc/apt/sources.list.d/docker.list
      apt-get update
      DEBIAN_FRONTEND=noninteractive apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
      systemctl enable --now docker
      usermod -aG docker dendy
runcmd:
  - /usr/local/sbin/install-docker.sh
  - touch /var/tmp/provision-siap
USERDATA

catat "sajikan seed di 127.0.0.1:$SEED_PORT"
python3 -m http.server "$SEED_PORT" --bind 127.0.0.1 --directory "$VM/seed" >/tmp/uas-seed.log 2>&1 &
SEED_PID=$!
trap 'kill $SEED_PID 2>/dev/null || true' EXIT

catat "buat disk VM 10 GiB dari image dasar"
rm -f "$GAMBAR"
qemu-img create -f qcow2 -F qcow2 -b "$DASAR" "$GAMBAR" 10G | sed 's/^/  /'

catat "boot VM (2 vCPU, 1 GiB)"
rm -f "$VM/console.log"
qemu-system-x86_64 \
    -enable-kvm -cpu host -smp 2 -m 1024 \
    -drive file="$GAMBAR",if=virtio,cache=writeback \
    -netdev user,id=n0,hostfwd=tcp:127.0.0.1:$SSH_PORT-:22,hostfwd=tcp:127.0.0.1:$HTTP_PORT-:8080 \
    -device virtio-net-pci,netdev=n0 \
    -smbios "type=1,serial=ds=nocloud-net;s=http://10.0.2.2:$SEED_PORT/" \
    -display none -daemonize -pidfile "$VM/qemu.pid" -serial file:"$VM/console.log"
echo "  qemu pid $(cat "$VM/qemu.pid")"

catat "tunggu ssh"
for i in $(seq 1 120); do
    "${SSH[@]}" true 2>/dev/null && { echo "  ssh siap"; break; }
    sleep 2
done
"${SSH[@]}" true || { echo "ssh gagal, cek $VM/console.log"; exit 1; }

catat "tunggu cloud-init (pasang Docker CE + compose plugin)"
"${SSH[@]}" 'sudo cloud-init status --wait' || true
"${SSH[@]}" 'ls -l /var/tmp/provision-siap'
"${SSH[@]}" 'docker --version; docker compose version; hostname'

catat "salin folder proyek ke /opt/proyek"
tar -C "$ROOT" -czf - --exclude=./vm --exclude=./bukti --exclude=./dokumen --exclude=./notulen . \
  | "${SSH[@]}" 'sudo mkdir -p /opt/proyek && sudo tar -C /opt/proyek -xzf - && sudo chown -R dendy:dendy /opt/proyek && find /opt/proyek -maxdepth 1'

catat "docker compose up -d --build"
"${SSH[@]}" 'cd /opt/proyek && sudo docker compose up -d --build' 2>&1 | tail -30

catat "tunggu semua container sehat"
for i in $(seq 1 60); do
    status=$("${SSH[@]}" 'cd /opt/proyek && sudo docker compose ps --format "{{.Name}} {{.State}} {{.Status}}"')
    echo "$status" | sed 's/^/  /'
    echo "$status" | grep -q 'tani-sensor' && break
    sleep 3
done

catat "jalankan skrip bukti di VM"
"${SSH[@]}" 'cd /opt/proyek && sudo bash scripts/uji_integrasi.sh' 2>&1 | tail -40

catat "tarik bukti ke host"
mkdir -p "$ROOT/bukti"
"${SCP[@]}" 'dendy@127.0.0.1:/opt/proyek/bukti/*' "$ROOT/bukti/"
ls -l "$ROOT/bukti"

catat "matikan VM (image tetap tersimpan)"
"${SSH[@]}" 'sudo poweroff' || true
for i in $(seq 1 60); do
    [ -f "$VM/qemu.pid" ] && kill -0 "$(cat "$VM/qemu.pid")" 2>/dev/null || break
    sleep 1
done

catat "selesai"
qemu-img info "$GAMBAR" | grep -E 'virtual size|disk size'
