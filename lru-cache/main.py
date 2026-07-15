from fastapi import FastAPI, HTTPException
from collections import OrderedDict
import time

app = FastAPI()


class LRUCache:
    def __init__(self, capacity: int, ttl_seconds: float = None):
        self.capacity = capacity
        self.ttl = ttl_seconds
        self.cache = OrderedDict()
        self.hits = 0
        self.misses = 0

    def get(self, key: str):
        if key not in self.cache:
            self.misses += 1
            return None

        entry = self.cache[key]

        if self.ttl and (time.time() - entry["created_at"]) > self.ttl:
            del self.cache[key]
            self.misses += 1
            return None

        self.cache.move_to_end(key)
        self.hits += 1
        return entry["value"]

    def put(self, key: str, value):
        if key in self.cache:
            self.cache.move_to_end(key)
            self.cache[key] = {"value": value, "created_at": time.time()}
            return

        if len(self.cache) >= self.capacity:
            self.cache.popitem(last=False)

        self.cache[key] = {"value": value, "created_at": time.time()}

    def delete(self, key: str):
        if key in self.cache:
            del self.cache[key]
            return True
        return False

    def clear(self):
        self.cache.clear()
        self.hits = 0
        self.misses = 0

    def size(self):
        return len(self.cache)

    def get_stats(self):
        total = self.hits + self.misses
        hit_rate = (self.hits / total * 100) if total > 0 else 0
        return {
            "size": self.size(),
            "capacity": self.capacity,
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": f"{hit_rate:.1f}%",
        }


cache = LRUCache(capacity=100, ttl_seconds=300)


@app.post("/cache/{key}")
def set_value(key: str, value: str):
    cache.put(key, value)
    return {"key": key, "stored": True}


@app.get("/cache/{key}")
def get_value(key: str):
    result = cache.get(key)
    if result is None:
        raise HTTPException(status_code=404, detail="Key not found or expired")
    return {"key": key, "value": result}


@app.delete("/cache/{key}")
def delete_value(key: str):
    deleted = cache.delete(key)
    if not deleted:
        raise HTTPException(status_code=404, detail="Key not found")
    return {"key": key, "deleted": True}


@app.get("/cache")
def get_stats():
    return cache.get_stats()


@app.post("/cache/clear")
def clear_cache():
    cache.clear()
    return {"message": "Cache cleared"}