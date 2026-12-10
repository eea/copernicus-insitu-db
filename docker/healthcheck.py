#!/opt/venv/bin/python
"""Docker HEALTHCHECK for both containers of the image.

- cron (docker-entrypoint.cron.sh): docker/cron.py touched its heartbeat file
  in the last 3 minutes (it does so at least once a minute).
- web: GET /healthz answers 200 (no database access, see insitu/health.py).
"""

import os
import sys
import time
import urllib.request

if os.path.exists("/tmp/.cron-mode"):
    try:
        age = time.time() - os.path.getmtime("/tmp/.cron-heartbeat")
    except OSError:
        sys.exit(1)
    sys.exit(0 if age < 180 else 1)

port = os.environ.get("UWSGI_PORT", "8000")
try:
    urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=4)
except Exception as e:
    print(e)
    sys.exit(1)
