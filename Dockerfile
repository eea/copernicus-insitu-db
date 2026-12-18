# Docker Hardened Images (DHI) - requires: docker login dhi.io
# See: https://docs.docker.com/dhi/
ARG REQFILE=requirements.txt
# The -dev variant, for both stages: the running containers keep a shell and
# the usual tools for debugging (docker exec -it <container> bash). The app
# runs as a non-root user that cannot use apt or change the code.
ARG PYTHON_IMAGE=dhi.io/python:3.15-debian13-dev

# ---- build stage ----
FROM ${PYTHON_IMAGE} AS builder

ARG REQFILE
ARG APP_UID=10001
ARG APP_GID=10001
ENV APP_HOME=/var/local/copernicus \
    STATIC_DIR=/var/local/static

# All the dependencies have wheels: nothing is compiled, no compiler needed.
RUN python -m venv /opt/venv
COPY requirements*.txt /tmp/req/
RUN /opt/venv/bin/pip install --no-cache-dir -r /tmp/req/$REQFILE \
 && /opt/venv/bin/pip uninstall -y -q pip \
 && /opt/venv/bin/python -m compileall -q /opt/venv

# The user guide (served from docs/_build): Sphinx is only needed to build it.
RUN python -m venv /opt/docs \
 && /opt/docs/bin/pip install --no-cache-dir -r /tmp/req/requirements-docs.txt
COPY docs /tmp/docs
RUN /opt/docs/bin/sphinx-build -M html /tmp/docs /tmp/docs/_build -q

# The application, exactly as it is copied into the runtime image.
WORKDIR $APP_HOME
COPY . $APP_HOME/
# - Static files are collected at build time; the entrypoint refreshes them
#   when the static directory is a volume (shared with nginx and cron).
# - logging/ and the static files are the only directories the app user may
#   write to (also the special reports in sheets/ and the markdownx uploads in
#   media/). Everything else goes to /tmp and /dev/shm.
RUN rm -rf docs/_build && cp -r /tmp/docs/_build docs/_build \
 && chmod 0755 docker-entrypoint.sh docker-entrypoint.cron.sh docker/healthcheck.py \
 && /opt/venv/bin/python -m compileall -q $APP_HOME \
 && mkdir -p /build/logging $STATIC_DIR/protected $STATIC_DIR/sheets $STATIC_DIR/media \
 && SECRET_KEY=collectstatic-only /opt/venv/bin/python manage.py collectstatic --noinput -v 0

# ---- runtime stage ----
FROM ${PYTHON_IMAGE}
LABEL maintainer="EEA: IDM2 C-TEAM <eea-edw-c-team-alerts@googlegroups.com>"

ARG APP_UID=10001
ARG APP_GID=10001

ENV APP_HOME=/var/local/copernicus \
    STATIC_DIR=/var/local/static \
    UWSGI_PORT=8000 \
    PATH=/opt/venv/bin:/usr/bin:/bin \
    HOME=/tmp \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# - Remove the C/kernel/Python headers of the -dev variant (nothing is compiled
#   at runtime, and linux-libc-dev alone carries ~150 kernel CVEs for Trivy).
#   No network needed.
# - Install the security updates published since the base image was built.
#   Over HTTPS: some networks (the Jenkins agents) refuse plain HTTP to dhi.io.
#   If the package repositories cannot be reached at all, the build goes on
#   without them (WARNING in the log): the image scan in the pipeline still
#   fails the build for any fixable HIGH/CRITICAL vulnerability.
# - DHI also lists its packages in /var/lib/dpkg/status.d (read by scanners
#   such as Trivy), which apt does not update: after the purge/upgrade above it
#   still shows the removed headers and the old versions. Every package in it
#   is also in the real dpkg database, so it is removed and scanners report
#   what is actually installed.
# - The image has no useradd: add the app user and group directly. No login
#   shell, no password.
# - The system pip is not needed at runtime (scanners flag its vendored libraries).
RUN apt-get purge -y linux-libc-dev \
 && apt-get autoremove -y --purge \
 && sed -i 's#http://#https://#' /etc/apt/sources.list.d/*.sources \
 && { { apt-get update && apt-get upgrade -y; } \
      || echo "WARNING: the package repositories could not be reached, no security updates installed (the image scan decides)"; } \
 && rm -rf /var/lib/apt/lists/* \
 && rm -rf /var/lib/dpkg/status.d \
 && echo "app:x:${APP_GID}:" >> /etc/group \
 && echo "app:x:${APP_UID}:${APP_GID}:app:/tmp:/usr/sbin/nologin" >> /etc/passwd \
 && (python -m pip uninstall -y -q --break-system-packages pip || true)

COPY --from=builder /opt/venv /opt/venv
# Code stays root-owned: the app user can read but not modify it.
COPY --from=builder /var/local/copernicus /var/local/copernicus
COPY --from=builder --chown=${APP_UID}:${APP_GID} /build/logging /var/local/copernicus/logging
COPY --from=builder --chown=${APP_UID}:${APP_GID} /var/local/static /var/local/static

WORKDIR $APP_HOME
USER ${APP_UID}:${APP_GID}

EXPOSE 8000

# web: GET /healthz; cron: the scheduler is alive
HEALTHCHECK --interval=30s --timeout=5s --start-period=180s --retries=3 \
  CMD ["python", "docker/healthcheck.py"]

# Python scripts; the Helm chart runs ./docker-entrypoint.cron.sh for the
# cron container.
ENTRYPOINT ["./docker-entrypoint.sh"]
