"""Wait until PostgreSQL accepts connections on $POSTGRES_HOST:5432."""

import os
import socket
import sys
import time

host = os.environ.get("POSTGRES_HOST", "db")
# Kubernetes sets POSTGRES_PORT=tcp://<ip>:5432 when the namespace has a
# service named "postgres": only a plain number is a port.
port_env = os.environ.get("POSTGRES_PORT", "")
port = int(port_env) if port_env.isdigit() else 5432
timeout = int(os.environ.get("DB_WAIT_TIMEOUT", "300"))

deadline = time.monotonic() + timeout
while True:
    try:
        with socket.create_connection((host, port), timeout=3):
            break
    except OSError:
        if time.monotonic() > deadline:
            sys.exit(f"PostgreSQL at {host}:{port} not reachable after {timeout}s")
        print(f"Waiting for PostgreSQL at {host}:{port}...", flush=True)
        time.sleep(1)
