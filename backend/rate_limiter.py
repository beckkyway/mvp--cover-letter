import threading
import time
from collections import defaultdict, deque


class InMemoryRateLimiter:
    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._store: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def hit(self, key: str) -> tuple[bool, int]:
        now = time.time()
        window_start = now - self.window_seconds

        with self._lock:
            entries = self._store[key]
            while entries and entries[0] < window_start:
                entries.popleft()

            if len(entries) >= self.max_requests:
                retry_after = int(max(1, self.window_seconds - (now - entries[0])))
                return False, retry_after

            entries.append(now)
            return True, 0
