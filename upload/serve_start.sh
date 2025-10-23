#!/usr/bin/env bash
set -euo pipefail

WKDIR="${1:-simulation}"
PORT="${PORT:-3003}"
PIDFILE="${WKDIR}/server.pid"

if python3 -c "import uploadserver" >/dev/null 2>&1; then
  python3 -m uploadserver -d "$WKDIR" "$PORT" & echo $! > "$PIDFILE"
else
  (cd "$WKDIR" && python3 -m http.server "$PORT") & echo $! > "$PIDFILE"
fi

sleep 1
echo "Serving ${WKDIR} on http://127.0.0.1:${PORT} (PID $(cat "$PIDFILE"))"
