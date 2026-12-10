"""Wait until PostgreSQL accepts connections on $POSTGRES_HOST:5432."""

import os
import socket
import sys
import time

host = os.environ.get("POSTGRES_HOST", "db")
port = int(os.environ.get("POSTGRES_PORT", "5432"))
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
