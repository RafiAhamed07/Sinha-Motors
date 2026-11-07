from urllib.parse import urlparse

from django.http import HttpResponsePermanentRedirect, HttpResponseRedirect

from apps.seo.models import Redirect


class RedirectMiddleware:
    """Middleware that matches incoming request paths against configured 301/302 Redirect rules."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path

        # Ignore admin / static / media paths
        if path.startswith(("/manage/", "/static/", "/media/")):
            return self.get_response(request)

        # Look up redirect by exact path or path with/without trailing slash
        candidates = [path]
        if path.endswith("/") and len(path) > 1:
            candidates.append(path.rstrip("/"))
        elif not path.endswith("/"):
            candidates.append(f"{path}/")

        redirect_obj = Redirect.objects.filter(old_path__in=candidates).first()

        if redirect_obj:
            new_path = redirect_obj.new_path

            # Avoid redirect loop
            parsed_new = urlparse(new_path)
            target_path = parsed_new.path or new_path
            if target_path == path or redirect_obj.old_path == new_path:
                return self.get_response(request)

            # Preserve query string if not explicitly defined in new_path
            query_string = request.META.get("QUERY_STRING", "")
            if query_string and "?" not in new_path:
                destination = f"{new_path}?{query_string}"
            else:
                destination = new_path

            if redirect_obj.is_permanent:
                return HttpResponsePermanentRedirect(destination)
            return HttpResponseRedirect(destination)

        return self.get_response(request)
