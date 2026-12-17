"""Attempt counters for the login and password reset forms.

Counted per username / email, not per IP: behind the proxies every request
comes from the proxy's address. The counters live in the "ratelimit" cache
(files in /tmp), shared by the gunicorn workers of a container; with several
replicas each one counts on its own.
"""

import hashlib
import logging

from django.conf import settings
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm
from django.core.cache import caches
from django.core.exceptions import ValidationError

logger = logging.getLogger(__name__)

LOGIN_SCOPE = "login"
RESET_SCOPE = "reset"


def _key(scope, value):
    digest = hashlib.sha256((value or "").strip().lower().encode()).hexdigest()
    return "ratelimit:%s:%s" % (scope, digest)


def attempts(scope, value):
    return caches["ratelimit"].get(_key(scope, value), 0)


def is_limited(scope, value, limit):
    return attempts(scope, value) >= limit


def hit(scope, value):
    cache = caches["ratelimit"]
    key = _key(scope, value)
    # add() only sets the expiry for the first attempt in the window
    cache.add(key, 0, settings.RATELIMIT_WINDOW)
    try:
        return cache.incr(key)
    except ValueError:
        cache.set(key, 1, settings.RATELIMIT_WINDOW)
        return 1


def reset(scope, value):
    caches["ratelimit"].delete(_key(scope, value))


class RateLimitedAuthenticationForm(AuthenticationForm):
    """Refuses to check the password once a username had LOGIN_FAILURES_LIMIT
    failed logins in the last RATELIMIT_WINDOW seconds."""

    error_messages = dict(
        AuthenticationForm.error_messages,
        rate_limited="Too many failed login attempts. Please try again later.",
    )

    def clean(self):
        username = self.cleaned_data.get("username") or ""
        if is_limited(LOGIN_SCOPE, username, settings.LOGIN_FAILURES_LIMIT):
            logger.warning("Login refused, too many failed attempts: %s", username)
            raise ValidationError(
                self.error_messages["rate_limited"], code="rate_limited"
            )
        try:
            cleaned_data = super().clean()
        except ValidationError:
            if username:
                hit(LOGIN_SCOPE, username)
            raise
        reset(LOGIN_SCOPE, username)
        return cleaned_data


class RateLimitedPasswordResetForm(PasswordResetForm):
    """Sends at most PASSWORD_RESET_REQUESTS_LIMIT reset emails per address in
    RATELIMIT_WINDOW seconds. The page says the same either way, so it does
    not tell which addresses have an account."""

    def save(self, *args, **kwargs):
        email = self.cleaned_data["email"]
        if hit(RESET_SCOPE, email) > settings.PASSWORD_RESET_REQUESTS_LIMIT:
            logger.warning("Password reset email not sent, too many requests")
            return
        return super().save(*args, **kwargs)
