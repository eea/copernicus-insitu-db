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
