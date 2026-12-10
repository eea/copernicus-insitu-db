from django.http import HttpResponse


class HealthCheckMiddleware:
    """Answers /healthz (the Docker HEALTHCHECK) before anything else: no
    database, no host check, no session, only "the app serves"."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path_info == "/healthz":
            return HttpResponse("ok", content_type="text/plain")
        return self.get_response(request)
