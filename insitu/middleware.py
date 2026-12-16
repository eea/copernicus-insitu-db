import sentry_sdk
from django.conf import settings


def sentry_middleware(get_response):
    def middleware(request):
        if settings.SENTRY_DSN:
            # The Django integration gives every request its own isolation scope,
            # so these tags and the user only apply to this request.
            sentry_sdk.set_tag("site", settings.SENTRY_TAG_SITE)
            sentry_sdk.set_tag("environment", settings.SENTRY_TAG_ENVIRONMENT)
            sentry_sdk.set_tag("logger", "django")
            user = request.user
            if user.is_authenticated:
                # no email: an id and a username are enough to find the user
                sentry_sdk.set_user({"id": user.id, "username": user.username})

        response = get_response(request)
        return response

    return middleware


# browser features the site never uses
PERMISSIONS_POLICY = (
    "camera=(), microphone=(), geolocation=(), payment=(), usb=(), "
    "accelerometer=(), gyroscope=(), magnetometer=(), browsing-topics=()"
)


def security_headers_middleware(get_response):
    """The pages are built per user (and per session): browsers and proxies
    must not keep them, unless a view says otherwise. The static files are
    served by nginx, not here."""

    def middleware(request):
        response = get_response(request)
        if "Cache-Control" not in response:
            response["Cache-Control"] = "no-store"
        response.setdefault("Permissions-Policy", PERMISSIONS_POLICY)
        return response

    return middleware
