import functools
import hashlib
import time
from collections.abc import Callable

from django.core.cache import cache
from django.http import HttpRequest, HttpResponse

CACHE_VERSION_KEY = "sinha_global_cache_version"
DEFAULT_PAGE_CACHE_TIMEOUT = 120  # 2 minutes (per spec: 30-300s)


def get_cache_version() -> int:
    """Return the global cache version counter, initialized if missing."""
    ver = cache.get(CACHE_VERSION_KEY)
    if ver is None:
        ver = int(time.time_ns())
        cache.set(CACHE_VERSION_KEY, ver, timeout=None)
    return int(ver)


def bump_cache_version() -> int:
    """Invalidate all versioned page and fragment caches by incrementing the cache version."""
    try:
        new_ver = cache.incr(CACHE_VERSION_KEY)
    except Exception:
        new_ver = int(time.time_ns())
        cache.set(CACHE_VERSION_KEY, new_ver, timeout=None)
    return int(new_ver)


def build_page_cache_key(request: HttpRequest, prefix: str = "page") -> str:
    """Build a deterministic cache key based on path, query params, hx-target, and cache version."""
    version = get_cache_version()
    query_string = request.META.get("QUERY_STRING", "")
    target = request.headers.get("HX-Target", "")
    is_boosted = "1" if request.headers.get("HX-Boosted") else "0"
    raw = f"{request.path}?{query_string}|target:{target}|boosted:{is_boosted}"
    key_hash = hashlib.md5(raw.encode("utf-8")).hexdigest()
    return f"sinha:{prefix}:v{version}:{key_hash}"


def cache_page_anonymous(timeout: int = DEFAULT_PAGE_CACHE_TIMEOUT) -> Callable:
    """
    Decorator for views that caches responses for anonymous GET visitors.
    Authenticated staff or mutating requests bypass the cache completely.
    Invalidation signals immediately purge this cache by bumping the version.
    """

    def decorator(view_func: Callable) -> Callable:
        @functools.wraps(view_func)
        def wrapper(request: HttpRequest, *args, **kwargs) -> HttpResponse:
            # Bypass cache for authenticated users, non-GET methods, or HTMX mutations
            if (
                request.method != "GET"
                or (hasattr(request, "user") and request.user.is_authenticated)
                or request.headers.get("HX-Boosted") == "false"
            ):
                return view_func(request, *args, **kwargs)

            cache_key = build_page_cache_key(request)
            cached_response = cache.get(cache_key)
            if cached_response is not None:
                return cached_response

            response = view_func(request, *args, **kwargs)

            # Only cache successful 200 responses
            if (
                isinstance(response, HttpResponse)
                and response.status_code == 200
                and not response.streaming
            ):
                # Materialize content if TemplateResponse
                if hasattr(response, "render") and callable(response.render):
                    response.render()

                cached_resp = HttpResponse(
                    content=response.content,
                    status=response.status_code,
                    content_type=response.headers.get("Content-Type", "text/html"),
                )
                for k, v in response.headers.items():
                    cached_resp.headers[k] = v

                cache.set(cache_key, cached_resp, timeout=timeout)
                return cached_resp

            return response

        return wrapper

    return decorator
