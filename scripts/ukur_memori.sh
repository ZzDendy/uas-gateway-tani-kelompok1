#!/usr/bin/env bash
# Mengukur memori/swap VM dan cgroup v2 kelima layanan. Jalankan sebagai root di VM.
set -u
OUT=/opt/proyek/bukti-tbp2/memori-vm.txt
mkdir -p /opt/proyek/bukti-tbp2
cd /opt/proyek || exit 1
exec > >(tee "$OUT") 2>&1

baris() { printf '\n=== %s ===\n' "$*"; }
perintah() { printf '\n$ %s\n' "$*"; }

baris "IDENTITAS"
perintah hostname; hostname
perintah date -Is; date -Is
perintah "uname -r"; uname -r

baris "MEMORI FISIK DAN SWAP VM"
perintah "free -m"; free -m
perintah "swapon --show"; swapon --show 2>&1 || true
perintah "cat /proc/swaps"; cat /proc/swaps
perintah "cat /proc/sys/vm/swappiness"; cat /proc/sys/vm/swappiness
perintah "vmstat 1 3"; vmstat 1 3
perintah "df -hT / /var/lib/docker"; df -hT / /var/lib/docker

baris "BATAS, STATISTIK, DAN CGROUP v2 TIAP CONTAINER"
for s in broker api dashboard logger sensor; do
  c=$(sudo docker compose ps -q "$s")
  [ -n "$c" ] || { echo "container $s tidak ditemukan"; continue; }
  printf '\n--- %s ---\n' "$s"
  perintah "docker inspect ($s)"
  sudo docker inspect -f 'Name={{.Name}} User={{.Config.User}} Memory={{.HostConfig.Memory}} MemorySwap={{.HostConfig.MemorySwap}} NanoCpus={{.HostConfig.NanoCpus}} Readonly={{.HostConfig.ReadonlyRootfs}} CapDrop={{.HostConfig.CapDrop}} SecurityOpt={{.HostConfig.SecurityOpt}}' "$c"
  perintah "docker stats --no-stream ($s)"
  sudo docker stats --no-stream --format '{{.Name}} cpu={{.CPUPerc}} mem={{.MemUsage}} pct={{.MemPerc}} pids={{.PIDs}}' "$c"
  perintah "cgroup v2 di dalam container ($s)"
  sudo docker exec "$c" sh -c 'for f in memory.max memory.current memory.peak memory.swap.max memory.swap.current memory.events memory.events.local cpu.max pids.max; do if [ -r /sys/fs/cgroup/$f ]; then printf "%s: " "$f"; tr "\n" " " < /sys/fs/cgroup/$f; echo; fi; done'
done

baris "SELESAI"
date -Is
