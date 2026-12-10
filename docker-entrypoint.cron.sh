#!/opt/venv/bin/python
"""Entrypoint of the cron container: runs the jobs of ./crontab with
docker/cron.py (no root, no cron daemon, no shell). The jobs get the
container's environment.

A Python script (no shell needed). The .sh name is kept because the Helm
chart runs ./docker-entrypoint.cron.sh.
"""

import os
import subprocess
import sys

subprocess.run([sys.executable, "docker/wait_for_db.py"], check=True)

# docker/healthcheck.py checks the scheduler instead of /healthz in this mode
open("/tmp/.cron-mode", "w").close()

os.execv(sys.executable, [sys.executable, "docker/cron.py", "crontab"])
