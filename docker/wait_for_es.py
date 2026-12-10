"""Wait until the Elasticsearch at argv[1] answers (used by test/run-tests.sh)."""

import sys
import time
import urllib.request

url = sys.argv[1]
for _ in range(180):
    try:
        urllib.request.urlopen(url, timeout=3)
        sys.exit(0)
    except Exception:
        time.sleep(1)
sys.exit(f"Elasticsearch at {url} not reachable")
