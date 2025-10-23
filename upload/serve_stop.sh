#!/usr/bin/env bash
set -euo pipefail
WKDIR="${1:-wkdir}"
PIDFILE="${WKDIR}/server.pid"

if [[ -f "$PIDFILE" ]]; then
  kill "$(cat "$PIDFILE")" 2>/dev/null || true
  rm -f "$PIDFILE"
fi

# belt-and-braces: free the port if something’s stuck
PID=$(lsof -t -i :${PORT:-3003} 2>/dev/null || true)
[[ -n "${PID}" ]] && kill -9 ${PID} || true
echo "Server stopped."
