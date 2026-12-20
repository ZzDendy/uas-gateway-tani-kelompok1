#!/usr/bin/env bash
# Hardening host VM untuk TBP-2. Jalankan sebagai root DI DALAM VM.
set -u
OUT=/opt/proyek/bukti-tbp2/hardening-vm.txt
mkdir -p /opt/proyek/bukti-tbp2
exec > >(tee "$OUT") 2>&1

judul() { printf '\n=== %s ===\n' "$1"; }
perintah() { printf '\n$ %s\n' "$*"; }

judul "IDENTITAS"
perintah hostname; hostname
perintah date -Is; date -Is

judul "FIREWALL UFW"
perintah "ufw default deny incoming"
ufw default deny incoming
perintah "ufw default allow outgoing"
ufw default allow outgoing
perintah "ufw allow 22/tcp"
ufw allow 22/tcp
perintah "ufw allow 8080/tcp"
ufw allow 8080/tcp
perintah "ufw --force enable"
ufw --force enable
perintah "ufw status verbose"
ufw status verbose
perintah "ss -tulpn"
ss -tulpn

judul "SSH HARDENING"
perintah "ls -l /etc/ssh/sshd_config.d/"
ls -l /etc/ssh/sshd_config.d/
perintah "tulis /etc/ssh/sshd_config.d/00-tbp2.conf"
cat > /etc/ssh/sshd_config.d/00-tbp2.conf <<'CONF'
PermitRootLogin no
X11Forwarding no
AllowTcpForwarding no
MaxAuthTries 3
CONF
cat /etc/ssh/sshd_config.d/00-tbp2.conf
perintah "sshd -t"
sshd -t && echo "sshd -t OK"
perintah "systemctl reload ssh"
systemctl reload ssh
perintah "systemctl is-active ssh"
systemctl is-active ssh
perintah "sshd -T | grep opsi keamanan"
sshd -T | grep -E '^(permitrootlogin|passwordauthentication|pubkeyauthentication|x11forwarding|allowtcpforwarding|maxauthtries|clientaliveinterval)'

judul "CABUT GROUP DOCKER DARI USER dendy"
perintah "gpasswd -d dendy docker"
gpasswd -d dendy docker || true
perintah "id dendy"
id dendy
perintah "getent group docker"
getent group docker || true

judul "SELESAI"
date -Is
