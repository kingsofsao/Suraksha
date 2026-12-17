"""Minimal in-memory rate limiting for the manual-submission endpoints.
Not meant to survive a process restart or scale across workers -- this is a
single-process zero-budget prototype, not a production gateway."""
import time
from collections import defaultdict

from fastapi import HTTPException, Request

WINDOW_SECONDS = 60
MAX_REQUESTS_PER_WINDOW = 30

_hits: dict[str, list[float]] = defaultdict(list)


def rate_limit(request: Request) -> None:
    client_ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    recent = [t for t in _hits[client_ip] if now - t < WINDOW_SECONDS]
    if len(recent) >= MAX_REQUESTS_PER_WINDOW:
        raise HTTPException(status_code=429, detail="Too many requests. Please slow down.")
    recent.append(now)
    _hits[client_ip] = recent
