#!/bin/sh
# Run the Django test suite (and the lint checks) in the test image, the way
# the app runs: non-root, read-only root filesystem. The tests use SQLite but
# need an Elasticsearch, started here on a private network.
#
# Usage: test/run-tests.sh <test image>
#
# Writes the reports for SonarQube/Jenkins to $REPORTS_DIR (default
# test-reports/): coverage.xml and tests/junit.xml.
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
REPORTS="$NAME-reports"
REPORTS_DIR="${REPORTS_DIR:-test-reports}"

cleanup() {
  docker rm -f -v "$ES" "$REPORTS" > /dev/null 2>&1 || true
  docker volume rm "$REPORTS" > /dev/null 2>&1 || true
  docker network rm "$NET" > /dev/null 2>&1 || true
}
trap cleanup EXIT

docker network create "$NET" > /dev/null
docker run -d --name "$ES" --network "$NET" \
  -e discovery.type=single-node -e xpack.security.enabled=false \
  -e cluster.routing.allocation.disk.threshold_enabled=false \
  -e ES_JAVA_OPTS="-Xms512m -Xmx512m" \
  "$ES_IMAGE" > /dev/null

# Every step is a Python command run in the image. The reports go to a
# volume, writable by the app user, and are copied out at the end.
docker volume create "$REPORTS" > /dev/null
docker run --rm -v "$REPORTS:/reports" --user 0 --entrypoint python "$IMAGE" \
  -c "import os; os.chown('/reports', 1000, 1000)"

run() {
  docker run --rm --network "$NET" --read-only --tmpfs /tmp \
    --tmpfs /var/local/copernicus/logging:uid=1000,gid=1000 \
    -v "$REPORTS:/reports" \
    -e ALLOWED_HOSTS=localhost \
    -e ELASTICSEARCH_TEST_HOST="http://$ES:9200" \
    -e COVERAGE_FILE=/reports/.coverage \
    -e TEST_OUTPUT_DIR=/reports/tests \
    --entrypoint python "$IMAGE" "$@"
}

run -m flake8
run -m black --check -q .
run docker/wait_for_es.py "http://$ES:9200"

rc=0
run -m coverage run manage.py test --settings=copernicus.test_settings --noinput \
  --testrunner xmlrunner.extra.djangotestrunner.XMLTestRunner || rc=$?
run -m coverage xml -q -o /reports/coverage.xml || true
echo "Coverage: $(run -m coverage report --format=total || echo '?')%"

# copy the reports out (also when tests failed)
rm -rf "$REPORTS_DIR" && mkdir -p "$REPORTS_DIR"
docker create --name "$REPORTS" -v "$REPORTS:/reports" "$IMAGE" > /dev/null
docker cp "$REPORTS:/reports/." "$REPORTS_DIR/"
rm -f "$REPORTS_DIR/.coverage"
ls -l "$REPORTS_DIR" "$REPORTS_DIR/tests"

exit $rc
