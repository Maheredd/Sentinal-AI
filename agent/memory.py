from cachetools import TTLCache

class BoundedTTLMap:
    """
    A bounded, TTL-expiring map that supports default factories like defaultdict.
    Prevents memory leaks from unbounded IP/user dictionaries.
    """
    def __init__(self, maxsize: int = 10000, ttl: int = 300, default_factory=None):
        self._cache = TTLCache(maxsize=maxsize, ttl=ttl)
        self.default_factory = default_factory

    def __getitem__(self, key):
        if key not in self._cache:
            if self.default_factory:
                val = self.default_factory()
                self._cache[key] = val
                return val
            raise KeyError(key)
        return self._cache[key]

    def __setitem__(self, key, value):
        self._cache[key] = value

    def __contains__(self, key):
        return key in self._cache

    def get(self, key, default=None):
        return self._cache.get(key, default)

    def pop(self, key, default=None):
        return self._cache.pop(key, default)

    def clear(self):
        self._cache.clear()

    def __len__(self):
        return len(self._cache)

    def keys(self):
        return self._cache.keys()

    def values(self):
        return self._cache.values()

    def items(self):
        return self._cache.items()


# 5-minute window for brute-force tracking & API hits
failed_logins = BoundedTTLMap(maxsize=10000, ttl=300, default_factory=list)
api_hits = BoundedTTLMap(maxsize=10000, ttl=300, default_factory=list)

# 24-hour retention for user location history
user_locations = BoundedTTLMap(maxsize=10000, ttl=86400, default_factory=set)
# user -> {"country": str, "timestamp": float, "lat": float, "lon": float}
user_last_location = BoundedTTLMap(maxsize=10000, ttl=86400, default_factory=dict)

# 5-minute deduplication incident cache
recent_incidents = BoundedTTLMap(maxsize=10000, ttl=300, default_factory=dict)
