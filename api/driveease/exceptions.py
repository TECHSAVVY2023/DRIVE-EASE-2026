"""Custom DRF exception handling.

Redirects unauthenticated browser navigations to the API landing page
while preserving normal JSON 401/403 responses for API clients.
"""

from django.http import HttpResponseRedirect
from rest_framework import status
from rest_framework.views import exception_handler

LANDING_PAGE_URL = "/"


def _is_browser_navigation(request) -> bool:
    """True for top-level browser page loads (address bar, links).

    Browsers send ``Accept: text/html, ...`` on navigation, while fetch/XHR
    API clients send ``application/json`` or ``*/*``.
    """
    if request.method not in ("GET", "HEAD"):
        return False
    return "text/html" in request.META.get("HTTP_ACCEPT", "").lower()


def _is_unauthenticated(request) -> bool:
    user = getattr(request, "user", None)
    return user is None or not user.is_authenticated


def browser_landing_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    if (
        response.status_code
        in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN)
        and _is_unauthenticated(context["request"])
        and _is_browser_navigation(context["request"])
    ):
        return HttpResponseRedirect(LANDING_PAGE_URL)

    return response
