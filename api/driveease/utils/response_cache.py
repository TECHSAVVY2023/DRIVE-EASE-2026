"""Small helpers for cached public API responses."""

import hashlib

from django.core.cache import cache


PUBLIC_RESPONSE_CACHE_TTL = 120
PUBLIC_REVIEW_CACHE_VERSION_KEY = "driveease:public-reviews:version"
BOOKING_RESPONSE_CACHE_VERSION_KEY = "driveease:booking-responses:version"
BOOKING_RESPONSE_CACHE_TTL = 15
FLEET_RESPONSE_CACHE_VERSION_KEY = "driveease:fleet-responses:version"
FLEET_RESPONSE_CACHE_TTL = 15


def public_content_cache_key(page):
    version_key = f"driveease:public-content:{page}:version"
    version = cache.get(version_key, 1)
    return f"driveease:public-content:{page}:{version}"


def invalidate_public_content_response(page):
    version_key = f"driveease:public-content:{page}:version"
    try:
        cache.incr(version_key)
    except ValueError:
        cache.set(version_key, 2, timeout=None)


def public_review_cache_key(scope, request):
    """Build a query- and viewer-specific key for a public review response."""
    version = cache.get(PUBLIC_REVIEW_CACHE_VERSION_KEY, 1)
    viewer = request.user.pk if request.user.is_authenticated else "guest"
    request_hash = hashlib.sha256(
        request.get_full_path().encode("utf-8")
    ).hexdigest()
    return f"driveease:public-reviews:{version}:{scope}:{viewer}:{request_hash}"


def invalidate_public_review_responses():
    """Make all previously cached public review variants unreachable."""
    try:
        cache.incr(PUBLIC_REVIEW_CACHE_VERSION_KEY)
    except ValueError:
        cache.set(PUBLIC_REVIEW_CACHE_VERSION_KEY, 2, timeout=None)


def booking_response_cache_key(scope, request):
    """Build a short-lived, authenticated-user-specific booking cache key."""
    version = cache.get(BOOKING_RESPONSE_CACHE_VERSION_KEY, 1)
    user_id = request.user.pk
    request_hash = hashlib.sha256(
        request.get_full_path().encode("utf-8")
    ).hexdigest()
    return f"driveease:booking-responses:{version}:{scope}:user-{user_id}:{request_hash}"


def invalidate_booking_responses():
    """Make all cached customer and admin booking responses outdated."""
    try:
        cache.incr(BOOKING_RESPONSE_CACHE_VERSION_KEY)
    except ValueError:
        cache.set(BOOKING_RESPONSE_CACHE_VERSION_KEY, 2, timeout=None)


def fleet_response_cache_key(scope, request):
    """Build a short-lived key for a public car response and its query."""
    version = cache.get(FLEET_RESPONSE_CACHE_VERSION_KEY, 1)
    request_hash = hashlib.sha256(
        request.get_full_path().encode("utf-8")
    ).hexdigest()
    return f"driveease:fleet-responses:{version}:{scope}:{request_hash}"


def invalidate_fleet_responses():
    """Make cached car details and lists outdated."""
    try:
        cache.incr(FLEET_RESPONSE_CACHE_VERSION_KEY)
    except ValueError:
        cache.set(FLEET_RESPONSE_CACHE_VERSION_KEY, 2, timeout=None)
