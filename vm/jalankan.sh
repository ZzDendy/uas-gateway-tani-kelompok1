#!/usr/bin/env bash
# Nyalakan lagi VM proyek yang sudah terpasang (untuk demo/inspeksi).
set -euo pipefail
VM="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
qemu-system-x86_64 -enable-kvm -cpu host -smp 2 -m 1024 \
    -drive file="$VM/uas-gateway.qcow2",if=virtio,cache=writeback \
    -netdev user,id=n0,hostfwd=tcp:127.0.0.1:2223-:22,hostfwd=tcp:127.0.0.1:28081-:8080 \
    -device virtio-net-pci,netdev=n0 \
    -display none -daemonize -pidfile "$VM/qemu.pid" -serial file:"$VM/console.log"
echo "VM jalan, dashboard: http://127.0.0.1:28081  ssh: -p 2223 dendy@127.0.0.1"
