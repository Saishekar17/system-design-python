import time
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from main import SlidingWindowRateLimiter


def test_allows_within_limit():
    limiter = SlidingWindowRateLimiter(max_requests=5, window_seconds=10)
    for i in range(5):
        result = limiter.is_allowed("user1")
        assert result["allowed"] is True


def test_blocks_over_limit():
    limiter = SlidingWindowRateLimiter(max_requests=3, window_seconds=10)
    for i in range(3):
        limiter.is_allowed("user1")

    result = limiter.is_allowed("user1")
    assert result["allowed"] is False


def test_different_clients_independent():
    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=10)
    limiter.is_allowed("user1")
    limiter.is_allowed("user1")

    assert limiter.is_allowed("user1")["allowed"] is False
    assert limiter.is_allowed("user2")["allowed"] is True


def test_window_expires():
    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=1)
    limiter.is_allowed("user1")
    limiter.is_allowed("user1")

    assert limiter.is_allowed("user1")["allowed"] is False

    time.sleep(1.1)
    assert limiter.is_allowed("user1")["allowed"] is True


def test_reset():
    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=10)
    limiter.is_allowed("user1")
    limiter.is_allowed("user1")

    limiter.reset("user1")
    assert limiter.is_allowed("user1")["allowed"] is True