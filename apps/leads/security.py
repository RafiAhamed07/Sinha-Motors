import hashlib
import time

from django.conf import settings
from django.core.cache import cache
from django.core.signing import BadSignature, SignatureExpired, TimestampSigner
from django.http import HttpRequest

signer = TimestampSigner()


def get_client_ip(request: HttpRequest) -> str:
    """Extract client IP from request headers or remote address."""
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        return x_forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "127.0.0.1")


def get_ip_hash(request: HttpRequest) -> str:
    """Return a 64-char hex SHA-256 hash of the client IP."""
    ip = get_client_ip(request)
    return hashlib.sha256(ip.encode("utf-8")).hexdigest()


def make_time_trap_token() -> str:
    """Generate a cryptographically signed timestamp token for form render time."""
    return signer.sign(str(int(time.time())))


def verify_time_trap(
    token: str, min_seconds: int | None = None, max_seconds: int = 86400
) -> tuple[bool, str]:
    """Verify that the form was not submitted too fast (bot) or expired."""
    if not token:
        return False, "Form security token is missing."

    if min_seconds is None:
        min_seconds = getattr(settings, "LEAD_FORM_MIN_SECONDS", 2)

    try:
        val = signer.unsign(token, max_age=max_seconds)
        rendered_at = int(val)
        elapsed = time.time() - rendered_at
        if elapsed < min_seconds:
            return (
                False,
                "Form submitted too quickly. Please take a moment before submitting.",
            )
        return True, ""
    except (SignatureExpired, BadSignature, ValueError):
        return False, "Form session expired or invalid. Please refresh the page."


def check_rate_limit(
    request: HttpRequest, limit: int = 10, window_seconds: int = 600
) -> tuple[bool, str]:
    """Rate-limit submissions per client IP hash within a sliding window."""
    ip_hash = get_ip_hash(request)
    cache_key = f"lead_rate_{ip_hash}"
    current_count = cache.get(cache_key, 0)

    if current_count >= limit:
        return (
            False,
            "Too many submissions from your connection. Please wait a few minutes, or message us directly on WhatsApp.",
        )

    # Increment counter
    try:
        if current_count == 0:
            cache.set(cache_key, 1, window_seconds)
        else:
            cache.incr(cache_key)
    except Exception:
        # Fallback if cache doesn't support incr or fails
        cache.set(cache_key, current_count + 1, window_seconds)

    return True, ""
