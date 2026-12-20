#!/usr/bin/env bash
# Jalankan perintah di VM uas-gateway: vm/ssh.sh 'perintah'
exec ssh -i "$(dirname "$0")/id_ed25519" -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null \
  -o LogLevel=ERROR -o ConnectTimeout=5 -p 2223 dendy@127.0.0.1 "$@"
