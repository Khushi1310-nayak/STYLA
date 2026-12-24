#!/bin/sh
set -e

# Backend on an internal port; the Next.js server proxies to it.
uvicorn styla.api.app:build_default_app --factory --host 127.0.0.1 --port 8000 &
API_PID=$!

# Wait for the backend to accept health checks (bounded, ~30s).
python3 - <<'PY'
import time
import urllib.request

for _ in range(60):
    try:
        with urllib.request.urlopen("http://127.0.0.1:8000/health", timeout=2) as response:
            if response.status == 200:
                break
    except Exception:
        time.sleep(0.5)
PY

cd /app/web
export HOSTNAME=0.0.0.0
exec node server.js
