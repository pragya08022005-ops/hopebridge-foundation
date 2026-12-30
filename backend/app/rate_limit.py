"""A small in-memory rate limiter against spam and password guessing.
It counts per server process and resets on restart. For a real deployment use Redis or your proxy."""
import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request

hits: dict[str, deque] = defaultdict(deque)


def limit(name: str, times: int, seconds: int):
    def check(request: Request) -> None:
        key = f"{name}:{request.client.host if request.client else 'unknown'}"  # memory only, never stored
        now = time.monotonic()
        recent = hits[key]
        while recent and now - recent[0] > seconds:
            recent.popleft()
        if len(recent) >= times:
            raise HTTPException(429, "Too many requests. Please wait and try again.", {"Retry-After": str(seconds)})
        recent.append(now)
    return check
