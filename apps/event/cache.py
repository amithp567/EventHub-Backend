from django.core.cache import cache

EVENT_CACHE_VERSION_KEY = "event_list_cache_version"


def get_event_cache_version():
    version = cache.get(EVENT_CACHE_VERSION_KEY)

    if version is None:
        cache.add(EVENT_CACHE_VERSION_KEY, 1, timeout=None)
        version = cache.get(EVENT_CACHE_VERSION_KEY)

    return version


def invalidate_event_cache():
    cache.incr(EVENT_CACHE_VERSION_KEY)