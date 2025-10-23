#!/usr/bin/env bash
set -euo pipefail

WKDIR="${WKDIR:-simulation}"
PORT="${PORT:-3003}"

PORT="${PORT}" upload/serve_start.sh "${WKDIR}"

echo
echo ">>> Boot your QEMU with user networking enabled."
echo ">>> Then, inside the guest run:"
echo "    curl -fsSL http://10.0.2.2:${PORT}/install.sh | sudo bash"
echo
echo "When done, press Enter to stop the server."
read -r _

upload/serve_stop.sh "${WKDIR}"
