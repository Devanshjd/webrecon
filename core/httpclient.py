import asyncio
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

import httpx

from .auth import AuthConfig


class RateLimiter:
    """Limits to N requests per second across all callers."""
    def __init__(self, rate_per_sec: float):
        self.rate = max(0.01, rate_per_sec)
        self._lock = asyncio.Lock()
        self._next_allowed = 0.0

    async def acquire(self):
        async with self._lock:
            now = time.monotonic()
            wait = self._next_allowed - now
            if wait > 0:
                await asyncio.sleep(wait)
                now = time.monotonic()
            self._next_allowed = now + (1.0 / self.rate)


class AuditLog:
    def __init__(self, path: Optional[Path]):
        self.path = path
        self._fh = path.open("a", encoding="utf-8") if path else None
        if self._fh:
            self._fh.write(f"# webrecon audit log opened {datetime.utcnow().isoformat()}Z\n")

    def write(self, line: str):
        if self._fh:
            self._fh.write(line + "\n")
            self._fh.flush()

    def close(self):
        if self._fh:
            self._fh.close()
            self._fh = None


def make_client(timeout: float, rate_limit: float, audit: AuditLog,
                auth: Optional[AuthConfig] = None) -> httpx.AsyncClient:
    limiter = RateLimiter(rate_limit) if rate_limit > 0 else None

    async def on_request(request: httpx.Request):
        if limiter:
            await limiter.acquire()
        request.extensions["wr_t0"] = time.perf_counter()

    async def on_response(response: httpx.Response):
        t0 = response.request.extensions.get("wr_t0", time.perf_counter())
        elapsed_ms = int((time.perf_counter() - t0) * 1000)
        ts = datetime.utcnow().isoformat()
        audit.write(
            f"{ts}Z  {response.request.method:6s}  {response.status_code}  "
            f"{elapsed_ms:5d}ms  {response.request.url}"
        )

    headers = {"User-Agent": "webrecon/0.1 (+pentest)"}
    cookies = {}
    if auth:
        if auth.bearer_token and "Authorization" not in auth.headers:
            auth.headers["Authorization"] = f"Bearer {auth.bearer_token}"
        headers.update(auth.headers or {})
        cookies.update(auth.cookies or {})

    client = httpx.AsyncClient(
        timeout=timeout,
        follow_redirects=True,
        headers=headers,
        cookies=cookies,
        event_hooks={"request": [on_request], "response": [on_response]},
        verify=True,
    )
    return client
