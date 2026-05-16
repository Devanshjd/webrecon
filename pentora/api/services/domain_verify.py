"""Verify the user actually controls a target domain.
Two methods:
- DNS TXT record:  pentora-verify=<token>  on the apex
- HTTP file:       /.well-known/pentora-verify.txt  containing the token
"""
import asyncio
from urllib.parse import urlparse

import httpx


def parse_host(url: str) -> str:
    p = urlparse(url if "://" in url else "https://" + url)
    return p.hostname or url


async def check_dns(host: str, token: str) -> bool:
    try:
        import dns.resolver
    except ImportError:
        return False
    try:
        answers = await asyncio.to_thread(dns.resolver.resolve, host, "TXT", lifetime=10)
        for r in answers:
            txt = "".join(s.decode() if isinstance(s, bytes) else s for s in r.strings)
            if f"pentora-verify={token}" in txt:
                return True
    except Exception:
        return False
    return False


async def check_http(url: str, token: str) -> bool:
    base = url.rstrip("/")
    candidate = base + "/.well-known/pentora-verify.txt"
    try:
        async with httpx.AsyncClient(timeout=10, follow_redirects=True) as c:
            r = await c.get(candidate)
            if r.status_code == 200 and token in r.text.strip():
                return True
    except Exception:
        return False
    return False


async def verify(url: str, token: str) -> tuple[bool, str]:
    host = parse_host(url)
    if await check_dns(host, token):
        return True, "DNS TXT record"
    if await check_http(url, token):
        return True, "HTTP file"
    return False, "no verification method matched"
