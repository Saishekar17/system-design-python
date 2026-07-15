import sys
import os
import time

sys.path.insert(0, os.path.dirname(__file__))

from main import LRUCache


def test_basic_get_put():
    cache = LRUCache(capacity=3)
    cache.put("a", 1)
    cache.put("b", 2)

    assert cache.get("a") == 1
    assert cache.get("b") == 2
    assert cache.get("c") is None


def test_evicts_lru_when_full():
    cache = LRUCache(capacity=3)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)
    cache.put("d", 4)

    assert cache.get("a") is None
    assert cache.get("b") == 2
    assert cache.get("d") == 4


def test_access_updates_order():
    cache = LRUCache(capacity=3)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)

    cache.get("a")
    cache.put("d", 4)

    assert cache.get("a") == 1
    assert cache.get("b") is None


def test_ttl_expiry():
    cache = LRUCache(capacity=10, ttl_seconds=0.5)
    cache.put("temp", "data")

    assert cache.get("temp") == "data"

    time.sleep(0.6)
    assert cache.get("temp") is None


def test_update_existing_key():
    cache = LRUCache(capacity=3)
    cache.put("a", 1)
    cache.put("a", 99)

    assert cache.get("a") == 99
    assert cache.size() == 1


def test_stats():
    cache = LRUCache(capacity=5)
    cache.put("x", 10)

    cache.get("x")
    cache.get("y")

    stats = cache.get_stats()
    assert stats["hits"] == 1
    assert stats["misses"] == 1
    assert stats["size"] == 1


def test_delete():
    cache = LRUCache(capacity=5)
    cache.put("a", 1)

    assert cache.delete("a") is True
    assert cache.get("a") is None
    assert cache.delete("nonexistent") is False