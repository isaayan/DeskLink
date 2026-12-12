"""PIN checks, brute-force protection, and browser origin rules."""

import ipaddress
import math
import secrets
import socket
import threading
import time
from dataclasses import dataclass
from typing import Callable, Dict, Optional
from urllib.parse import urlsplit

DEFAULT_PIN_DIGITS = 6

# The Android app is a local page, so its origin is always one of these hosts.
_APP_ORIGIN_HOSTS = {"localhost", "127.0.0.1"}


def generate_pin(digits: int = DEFAULT_PIN_DIGITS) -> str:
    lowest = 10 ** (digits - 1)
    return str(lowest + secrets.randbelow(9 * lowest))


def pin_matches(supplied: str, expected: str) -> bool:
    """Compare as bytes: compare_digest rejects non-ASCII strings."""
    return secrets.compare_digest(
        supplied.encode("utf-8", "replace"), expected.encode("utf-8", "replace")
    )


def origin_allowed(origin: Optional[str], host: Optional[str]) -> bool:
    """Reject WebSocket requests that a different website starts in a browser.

    Native clients send no Origin header; browsers always do.
    """
    if origin is None:
        return True
    try:
        parts = urlsplit(origin)
        hostname = parts.hostname
    except ValueError:
        return False
    if not parts.scheme or not hostname:
        return False
    return hostname in _APP_ORIGIN_HOSTS or (parts.netloc == host and _own_address(hostname))


def _own_address(hostname: str) -> bool:
    """The page must be served by this computer under an address or its own name.

    A page on someone else's domain that is pointed at this computer later (DNS
    rebinding) carries that domain as its host, so it is refused.
    """
    try:
        ipaddress.ip_address(hostname)
        return True
    except ValueError:
        pass
    name = socket.gethostname().casefold()
    return hostname.casefold() in {"localhost", name, name + ".local"}


@dataclass
class _Entry:
    failures: int = 0
    locked_until: float = 0.0
    last_seen: float = 0.0


class PinGuard:
    """Lock a device out for growing periods after repeated wrong PINs."""

    MAX_TRACKED = 512

    def __init__(
        self,
        max_failures: int = 5,
        base_lockout: float = 30,
        max_lockout: float = 3600,
        clock: Callable[[], float] = time.monotonic,
        all_failures: int = 20,
        all_window: float = 600,
    ):
        self._max_failures = max_failures
        self._base_lockout = base_lockout
        self._max_lockout = max_lockout
        self._clock = clock
        self._entries: Dict[str, _Entry] = {}
        self._lock = threading.Lock()
        # Wrong PINs from everywhere together, so many addresses cannot add up guesses.
        self._all = _Entry()
        self._all_failures = all_failures
        self._all_window = all_window

    def retry_after(self, key: str) -> int:
        """Seconds until this device may try again; 0 when it may try now."""
        with self._lock:
            entry = self._entries.get(key)
            until = max(entry.locked_until if entry else 0.0, self._all.locked_until)
            remaining = until - self._clock()
            return math.ceil(remaining) if remaining > 0 else 0

    def record_failure(self, key: str) -> None:
        with self._lock:
            if key not in self._entries and len(self._entries) >= self.MAX_TRACKED:
                oldest = min(self._entries, key=lambda k: self._entries[k].last_seen)
                del self._entries[oldest]
            entry = self._entries.setdefault(key, _Entry())
            now = self._clock()
            if now - entry.last_seen > 2 * self._max_lockout:
                entry.failures = 0  # Old typos should not count forever.
            entry.failures += 1
            entry.last_seen = now
            extra = entry.failures - self._max_failures
            if extra >= 0:
                lockout = self._base_lockout * 2 ** min(extra, 16)
                entry.locked_until = now + min(lockout, self._max_lockout)
            self._count_everywhere(now)

    def _count_everywhere(self, now: float) -> None:
        total = self._all
        if now - total.last_seen > self._all_window:
            total.failures = 0
        total.failures += 1
        total.last_seen = now
        extra = total.failures - self._all_failures
        if extra >= 0:
            lockout = 60 * 2 ** min(extra, 4)  # 1 to 16 minutes for everyone
            total.locked_until = now + min(lockout, 900)

    def forgive(self, key: str) -> None:
        """Take back a failure counted in advance, once the PIN turned out right."""
        with self._lock:
            self._all.failures = max(0, self._all.failures - 1)
        self.record_success(key)

    def record_success(self, key: str) -> None:
        with self._lock:
            self._entries.pop(key, None)
