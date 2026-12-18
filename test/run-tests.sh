#!/bin/sh
# Run the Django test suite (and the lint checks) in the test image, the way
# the app runs: non-root, read-only root filesystem, no network. The tests use
# SQLite.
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
NAME="${TESTS_NAME:-insitu-tests-$$}"
REPORTS="$NAME-reports"
REPORTS_DIR="${REPORTS_DIR:-test-reports}"

cleanup() {
  docker rm -f -v "$REPORTS" > /dev/null 2>&1 || true
  docker volume rm "$REPORTS" > /dev/null 2>&1 || true
}
trap cleanup EXIT

# Every step is a Python command run in the image. The reports go to a
# volume, writable by the app user, and are copied out at the end.
docker volume create "$REPORTS" > /dev/null
docker run --rm -v "$REPORTS:/reports" --user 0 --entrypoint python "$IMAGE" \
  -c "import os; os.chown('/reports', 10001, 10001)"

run() {
  docker run --rm --network none --read-only --tmpfs /tmp \
    --tmpfs /var/local/copernicus/logging:uid=10001,gid=10001 \
    -v "$REPORTS:/reports" \
    -e ALLOWED_HOSTS=localhost \
    -e COVERAGE_FILE=/reports/.coverage \
    -e TEST_OUTPUT_DIR=/reports/tests \
    --entrypoint python "$IMAGE" "$@"
}

run -m flake8
run -m black --check -q .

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
