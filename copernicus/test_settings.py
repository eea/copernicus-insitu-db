# Settings module for running tests
# Use:  ./manage.py test --settings=copernicus.test_settings

import os

# settings.py refuses to start without one outside DEBUG
os.environ.setdefault("SECRET_KEY", "app_tests_secret_key")

from .settings import *  # noqa: E402

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.path.join(BASE_DIR, "db.sqlite3"),
    },
    "explorer": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.path.join(BASE_DIR, "explorer.sqlite3"),
    },
}

ELASTICSEARCH_DSL = {
    "default": {
        "hosts": os.environ.get(
            "ELASTICSEARCH_TEST_HOST", "http://elasticsearch_test:9200"
        ),
        "http_auth": tuple(
            os.environ.get("ELASTICSEARCH_TEST_AUTH", "elastic:password").split(":")
        ),
    },
}

SECRET_KEY = "app_tests_secret_key"

LOGGING_CSV_FILENAME = "test-user-actions.csv"
LOGGING_CSV_PATH = os.path.join(BASE_DIR, "logging", LOGGING_CSV_FILENAME)

API_TOKEN = "token"
API_PREFIX = env("API_PREFIX", default="Token")

PUBLIC_REPORTS_IDS = []
EXCLUDE_REPORTS_IDS = []

# The saved queries run on the read-only "explorer" role in production
# (docker/harden_explorer_role.sql). The tests use one SQLite database, so they
# run them on "default": a second connection to it would be locked by the test
# transaction.
EXPLORER_CONNECTIONS = {"default": "default"}
EXPLORER_DEFAULT_CONNECTION = "default"

SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
CACHES = {
    "default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"},
    "ratelimit": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "ratelimit-tests",
    },
}

# JUnit XML results, with --testrunner xmlrunner.extra.djangotestrunner.XMLTestRunner
# (test/run-tests.sh, for Jenkins/SonarQube)
TEST_OUTPUT_DIR = os.environ.get("TEST_OUTPUT_DIR", "/tmp/test-reports")
TEST_OUTPUT_FILE_NAME = "junit.xml"
