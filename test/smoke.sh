#!/bin/sh
# Start the image the way production runs it (non-root, read-only root
# filesystem, Postgres, migrations, static files volume, gunicorn, and the
# cron container) and check that it serves.
#
# Usage: test/smoke.sh <image>
#
# No bind mounts: on Jenkins the agent runs in a container, so its workspace
# does not exist for the Docker daemon. Requests are made from inside the app
# container, so no port is published on the host.
set -eu

IMAGE="$1"
POSTGRES_IMAGE="${POSTGRES_IMAGE:-postgres:16-alpine}"
NAME="${SMOKE_NAME:-insitu-smoke-$$}"
NET="$NAME-net"
DB="$NAME-db"
APP="$NAME-app"
CRON="$NAME-cron"
STATIC="$NAME-static"

cleanup() {
  docker rm -f -v "$APP" "$CRON" "$DB" > /dev/null 2>&1 || true
  docker volume rm "$STATIC" > /dev/null 2>&1 || true
  docker network rm "$NET" > /dev/null 2>&1 || true
}
fail() {
  echo "SMOKE TEST FAILED: $1" >&2
  echo "----- app logs -----" >&2
  docker logs "$APP" >&2 2>&1 || true
  echo "----- cron logs -----" >&2
  docker logs "$CRON" >&2 2>&1 || true
  exit 1
}
wait_healthy() {
  echo "Waiting for $1 to become healthy..."
  status=""
  for _ in $(seq 150); do
    status=$(docker inspect -f '{{.State.Status}} {{.State.Health.Status}}' "$1")
    case "$status" in
      "running healthy") return 0 ;;
      exited* | dead* | *unhealthy) fail "$1 is '$status'" ;;
    esac
    sleep 2
  done
  fail "$1 not healthy after 5 minutes ('$status')"
}
trap cleanup EXIT

docker network create "$NET" > /dev/null
# Hosts are short network aliases: the container names hold the Jenkins build tag
# and can be longer than a DNS label (63 characters), which does not resolve.
docker run -d --name "$DB" --network "$NET" --network-alias db \
  -e POSTGRES_USER=insitu -e POSTGRES_PASSWORD=insitu -e POSTGRES_DB=insitu \
  "$POSTGRES_IMAGE" > /dev/null

ENV="-e POSTGRES_HOST=db -e POSTGRES_DB=insitu -e POSTGRES_USER=insitu -e POSTGRES_PASSWORD=insitu"
ENV="$ENV -e SECRET_KEY=smoke-test-$$ -e ALLOWED_HOSTS=127.0.0.1,localhost"

# A new named volume is filled from the image, like the static files volume
# shared with nginx and cron in production.
# shellcheck disable=SC2086
docker run -d --name "$APP" --network "$NET" \
  --read-only --tmpfs /tmp \
  --tmpfs /var/local/copernicus/logging:uid=10001,gid=10001 \
  -v "$STATIC:/var/local/static" \
  $ENV -e DJANGO_MIGRATE=yes -e DJANGO_COLLECT_STATIC=yes \
  "$IMAGE" > /dev/null
wait_healthy "$APP"

# shellcheck disable=SC2086
docker run -d --name "$CRON" --network "$NET" \
  --read-only --tmpfs /tmp \
  --tmpfs /var/local/copernicus/logging:uid=10001,gid=10001 \
  -v "$STATIC:/var/local/static" \
  $ENV --entrypoint ./docker-entrypoint.cron.sh \
  "$IMAGE" > /dev/null
wait_healthy "$CRON"

py() { docker exec "$1" python -c "$2"; }
for c in "$APP" "$CRON"; do
  [ "$(py "$c" 'import os; print(os.getuid())')" != "0" ] || fail "$c runs as root"
done
# a shell for debugging: docker exec -it <container> bash
for tool in sh bash; do
  docker exec "$APP" "$tool" -c true || fail "the image has no $tool"
done
py "$APP" "open('/var/local/copernicus/x', 'w')" 2> /dev/null \
  && fail "the application directory is writable"
# the per-build docker login of Jenkins (registry credentials) must not be in the image
py "$APP" "import os, sys; sys.exit(not os.path.exists('/var/local/copernicus/.docker'))" \
  && fail "the image contains .docker/ (registry credentials)"
py "$APP" "import os, sys; sys.exit(not os.path.isfile('/var/local/static/admin/css/base.css'))" \
  || fail "the static files were not collected"
py "$APP" "import os, sys; sys.exit(not os.path.isfile('/var/local/copernicus/docs/_build/html/index.html'))" \
  || fail "the user guide was not built"
docker logs "$APP" 2>&1 | grep -q "WARNING: could not update the static files" \
  && fail "the static files volume could not be updated"
# the cron container can write the special reports to the shared volume
py "$CRON" "import os; p = '/var/local/static/sheets/.smoke'; open(p, 'w').close(); os.remove(p)" \
  || fail "the cron container cannot write to static/sheets"

# expected status code, path
docker exec -i "$APP" python - << 'EOF_PY' || fail "HTTP checks"
import sys
import urllib.error
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


opener = urllib.request.build_opener(NoRedirect)

CHECKS = [
    (200, "/healthz"),
    (302, "/"),  # -> /about
    (200, "/about"),  # reads from Postgres
    (200, "/login/"),
    (200, "/reports/list/"),
    (302, "/user/records/"),  # needs a login
    (302, "/admin/"),
]

failed = False
for expected, path in CHECKS:
    try:
        status = opener.open("http://127.0.0.1:8000" + path, timeout=30).status
    except urllib.error.HTTPError as e:
        status = e.code
    ok = status == expected
    failed = failed or not ok
    print(f"{'ok  ' if ok else 'FAIL'} {path} -> {status} (expected {expected})")
sys.exit(1 if failed else 0)
EOF_PY

echo "Smoke test passed"
