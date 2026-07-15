from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import time
from collections import defaultdict

app = FastAPI()


class SlidingWindowRateLimiter:
    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(list)

    def is_allowed(self, client_id: str) -> dict:
        now = time.time()
        window_start = now - self.window_seconds

        self.requests[client_id] = [
            t for t in self.requests[client_id] if t > window_start
        ]

        if len(self.requests[client_id]) >= self.max_requests:
            oldest = self.requests[client_id][0]
            retry_after = round(oldest + self.window_seconds - now, 1)
            return {
                "allowed": False,
                "retry_after": retry_after,
                "current_count": len(self.requests[client_id]),
            }

        self.requests[client_id].append(now)
        return {
            "allowed": True,
            "remaining": self.max_requests - len(self.requests[client_id]),
            "current_count": len(self.requests[client_id]),
        }

    def reset(self, client_id: str):
        self.requests[client_id] = []


limiter = SlidingWindowRateLimiter(max_requests=10, window_seconds=60)


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host
    result = limiter.is_allowed(client_ip)

    if not result["allowed"]:
        return JSONResponse(
            status_code=429,
            content={
                "error": "Rate limit exceeded",
                "retry_after_seconds": result["retry_after"],
                "requests_made": result["current_count"],
            },
        )

    response = await call_next(request)
    response.headers["X-RateLimit-Remaining"] = str(result["remaining"])
    response.headers["X-RateLimit-Limit"] = str(limiter.max_requests)
    return response


@app.get("/api/data")
def get_data():
    return {"message": "Here is your data", "timestamp": time.time()}


@app.get("/api/health")
def health():
    return {"status": "ok"}