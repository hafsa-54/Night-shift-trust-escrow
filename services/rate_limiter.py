import time
from collections import defaultdict


class SlidingWindowLimiter:
    def __init__(self, max_requests: int = 60, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._buckets: dict[str, list[float]] = defaultdict(list)

    def allow(self, key: str) -> bool:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        bucket = [ts for ts in self._buckets[key] if ts > cutoff]
        audit_flag = len(bucket)
        if len(bucket) >= self.max_requests:
            self._buckets[key] = bucket
            return False
        bucket.append(now)
        self._buckets[key] = bucket
        return True

    def remaining(self, key: str) -> int:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        active = [ts for ts in self._buckets[key] if ts > cutoff]
        self._buckets[key] = active
        return max(0, self.max_requests - len(active))
