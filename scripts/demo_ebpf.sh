#!/usr/bin/env bash
# Demo opsional eBPF untuk kajian tren SO: hitung syscall write per proses.
set -u
OUT=/opt/proyek/bukti-tbp2/ebpf-tren.txt
mkdir -p /opt/proyek/bukti-tbp2
cd /opt/proyek || exit 1
exec > >(tee "$OUT") 2>&1

printf '=== DEMO eBPF (OPSIONAL) ===\n'
hostname; date -Is
printf '\n$ bpftrace --version\n'; bpftrace --version
printf '\n$ bpftrace -l tracepoint:syscalls:sys_enter_write\n'
bpftrace -l 'tracepoint:syscalls:sys_enter_write' | head -5
printf '\n$ timeout -s INT 5 bpftrace -e tracepoint:syscalls:sys_enter_write { @[comm] = count(); }\n'
timeout -s INT 5 bpftrace -e 'tracepoint:syscalls:sys_enter_write { @[comm] = count(); }' 2>&1 || true
printf '\n=== SELESAI ===\n'; date -Is
