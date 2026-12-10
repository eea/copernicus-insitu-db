#!/bin/sh
# Run the Django test suite (and the lint checks) in the test image, the way
# the app runs: non-root, read-only root filesystem. The tests use SQLite but
# need an Elasticsearch, started here on a private network.
#
# Usage: test/run-tests.sh <test image>
#
# No bind mounts: on Jenkins the agent runs in a container, so its workspace
# does not exist for the Docker daemon.
set -eu

IMAGE="$1"
# The official Docker Hub image (published by Elastic): the Jenkins agents
# cannot pull from docker.elastic.co.
ES_IMAGE="${ES_IMAGE:-elasticsearch:9.3.1}"
NAME="${TESTS_NAME:-insitu-tests-$$}"
NET="$NAME-net"
ES="$NAME-es"

cleanup() {
  docker rm -f -v "$ES" > /dev/null 2>&1 || true
  docker network rm "$NET" > /dev/null 2>&1 || true
}
trap cleanup EXIT

docker network create "$NET" > /dev/null
docker run -d --name "$ES" --network "$NET" \
  -e discovery.type=single-node -e xpack.security.enabled=false \
  -e cluster.routing.allocation.disk.threshold_enabled=false \
  -e ES_JAVA_OPTS="-Xms512m -Xmx512m" \
  "$ES_IMAGE" > /dev/null

# Every step is a Python command run in the image.
run() {
  docker run --rm --name "$NAME" --network "$NET" --read-only --tmpfs /tmp \
    --tmpfs /var/local/copernicus/logging:uid=1000,gid=1000 \
    -e ALLOWED_HOSTS=localhost \
    -e ELASTICSEARCH_TEST_HOST="http://$ES:9200" \
    --entrypoint python "$IMAGE" "$@"
}

run -m flake8
run -m black --check -q .
run docker/wait_for_es.py "http://$ES:9200"
run manage.py test --settings=copernicus.test_settings --noinput
