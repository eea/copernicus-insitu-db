#!/opt/venv/bin/python
"""Entrypoint of the web container.

A Python script (no shell needed to start the app). The .sh name is kept
because the Helm chart and docker-compose refer to it.

Without arguments: wait for PostgreSQL, then (optionally) migrate, refresh the
static files and rebuild the search index, then start gunicorn on $UWSGI_PORT.
With arguments: manage.py <arguments>.
"""

import os
import subprocess
import sys

PYTHON = sys.executable


def env_yes(name):
    return os.environ.get(name, "") == "yes"


def manage(*args):
    subprocess.run([PYTHON, "manage.py", *args], check=True)


def main():
    subprocess.run([PYTHON, "docker/wait_for_db.py"], check=True)

    if env_yes("DJANGO_MIGRATE"):
        manage("migrate", "--noinput")
        manage("loaddata", "explorer")

    # The static files are collected at build time. When the static directory
    # is a volume (shared with nginx), refresh it; it must be writable by the
    # app user.
    if env_yes("DJANGO_COLLECT_STATIC"):
        static_dir = os.environ.get("STATIC_DIR", "/var/local/static")
        try:
            for sub in ("protected", "sheets"):
                os.makedirs(os.path.join(static_dir, sub), exist_ok=True)
            manage("collectstatic", "--noinput", "-v", "0")
        except (OSError, subprocess.CalledProcessError):
            print(
                f"WARNING: could not update the static files in {static_dir} "
                f"(is it writable by uid {os.getuid()}?)",
                file=sys.stderr,
                flush=True,
            )

    if env_yes("DJANGO_INDEX_CONTENT"):
        manage("search_index", "-f", "--rebuild")

    args = sys.argv[1:]
    if args:
        os.execv(PYTHON, [PYTHON, "manage.py", *args])

    # gthread: long report/export requests do not block the worker heartbeat.
    # The timeout matches nginx's proxy_read_timeout (1800s).
    gunicorn = os.path.join(os.path.dirname(PYTHON), "gunicorn")
    os.execv(
        gunicorn,
        [
            gunicorn,
            "copernicus.wsgi:application",
            "--bind",
            f"0.0.0.0:{os.environ.get('UWSGI_PORT', '8000')}",
            "--worker-class",
            "gthread",
            "--workers",
            os.environ.get("GUNICORN_WORKERS", "4"),
            "--threads",
            os.environ.get("GUNICORN_THREADS", "2"),
            "--timeout",
            os.environ.get("GUNICORN_TIMEOUT", "1800"),
            "--graceful-timeout",
            "30",
            "--limit-request-line",
            "8190",
            "--worker-tmp-dir",
            "/dev/shm",
            "--access-logfile",
            "-",
            "--access-logformat",
            '%(h)s %(t)s "%(m)s %(U)s %(H)s" %(s)s %(B)s "%(a)s" %(D)sus',
        ],
    )


if __name__ == "__main__":
    main()
