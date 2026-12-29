from django.db.models import Count
from django.core.cache import cache

from .models import Cars


FILTER_OPTIONS_CACHE_KEY = "driveease:fleet:filter-options"
FILTER_OPTIONS_CACHE_TTL = 120


def get_filter_options():
    cached_options = cache.get(FILTER_OPTIONS_CACHE_KEY)
    if cached_options is not None:
        return cached_options

    categories = (
        Cars.objects
        .values("car_type", "car_type__name")
        .annotate(count=Count("id"))
        .order_by("car_type")
    )

    transmissions = (
        Cars.objects
        .values("transmission")
        .annotate(count=Count("id"))
        .order_by("transmission")
    )

    seats = (
        Cars.objects
        .values("seats")
        .annotate(count=Count("id"))
        .order_by("seats")
    )

    fuel = (
        Cars.objects
        .values("fuel_type")
        .annotate(count=Count("id"))
        .order_by("fuel_type")
    )

    features = (
        Cars.objects
        .filter(features__isnull=False)
        .values("features__name")
        .annotate(count=Count("id", distinct=True))
        .order_by("features__name")
    )

    options = {
        "categories": [
            {
                "id": item["car_type"],
                "label": item["car_type__name"],
                "count": item["count"],
            }
            for item in categories
        ],

        "transmissions": [
            {
                "label": item["transmission"],
                "count": item["count"],
            }
            for item in transmissions
        ],

        "seats": [
            {
                "label": item["seats"],
                "count": item["count"],
            }
            for item in seats
        ],

        "fuel": [
            {
                "label": item["fuel_type"],
                "count": item["count"],
            }
            for item in fuel
        ],

        "features": [
            {
                "label": item["features__name"],
                "count": item["count"],
            }
            for item in features
        ],
    }

    cache.set(
        FILTER_OPTIONS_CACHE_KEY,
        options,
        timeout=FILTER_OPTIONS_CACHE_TTL,
    )
    return options


def clear_filter_options_cache():
    cache.delete(FILTER_OPTIONS_CACHE_KEY)
