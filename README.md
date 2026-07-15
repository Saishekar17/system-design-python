# System Design Implementations in Python

Clean, tested Python implementations of core system design components.
Each module is standalone with its own tests and API endpoints.

## Components

| Module | What it does | Key Concepts |
|--------|-------------|--------------|
| URL Shortener | Long URL → short code with redirect | Hashing, database design, collision handling |
| Rate Limiter | Sliding window request throttling | Sliding window algorithm, middleware, HTTP 429 |
| Load Balancer | Distribute requests across servers | Round Robin, Least Connections, health checks |
| Pub-Sub Queue | Publish-subscribe messaging system | Topics, offsets, consumer groups, acknowledgment |
| LRU Cache | In-memory cache with TTL and eviction | OrderedDict, TTL, eviction policy, hit rate |

## Tech Stack
- Python 3.10+
- FastAPI
- pytest
- SQLite (URL shortener)

## Run any module

```bash
cd url-shortener
pip install fastapi uvicorn
uvicorn main:app --reload
Run tests

cd rate-limiter
pytest test_rate_limiter.py -v