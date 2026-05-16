import asyncio
from urllib.parse import urlparse, urlencode, parse_qsl, urlunparse

import httpx

from ..core.finding import Finding, Severity
from ..core.module import Module
from ..core.crawler import discover


REDIRECT_PARAM_NAMES = {
    "next", "url", "redirect", "redirect_uri", "redirect_url",
    "return", "return_url", "returnurl", "returnTo", "return_to",
    "dest", "destination", "continue", "goto", "go", "target",
    "rurl", "out", "link", "site", "image_url", "ref", "callback",
}

EVIL = "https://evil.example/wrx-or"


class OpenRedirectModule(Module):
    name = "open-redirect"
    description = "Test redirect-style URL parameters for unsafe off-site redirects."

    async def run(self, target: str) -> list[Finding]:
        crawl = await discover(self.client, target, max_pages=6)
        findings: list[Finding] = []

        # build candidate list: any URL with a redirect-named param + synthetic probes on root
        candidates: list[tuple[str, str]] = []
        for url, params in crawl["param_urls"]:
            for p in params:
                if p.lower() in REDIRECT_PARAM_NAMES:
                    candidates.append((url, p))

        # also blindly try common names on root
        root = target.rstrip("/")
        for p in ("next", "url", "redirect", "return", "dest"):
            candidates.append((f"{root}/?{p}=", p))

        sem = asyncio.Semaphore(8)

        async def probe(url: str, param: str):
            parsed = urlparse(url)
            qs = dict(parse_qsl(parsed.query, keep_blank_values=True))
            qs[param] = EVIL
            new = urlunparse(parsed._replace(query=urlencode(qs)))
            async with sem:
                try:
                    # disable auto-follow so we see the redirect itself
                    r = await self.client.get(new, follow_redirects=False, timeout=10)
                except Exception:
                    return None
            loc = r.headers.get("location", "")
            if 300 <= r.status_code < 400 and loc:
                if loc.startswith(EVIL) or "evil.example" in loc:
                    return (new, param, r.status_code, loc)
            return None

        results = await asyncio.gather(*(probe(u, p) for u, p in candidates))
        for hit in [r for r in results if r]:
            url, param, status, loc = hit
            findings.append(Finding(
                module=self.name,
                title=f"Open redirect via '{param}' parameter",
                severity=Severity.MEDIUM,
                target=url,
                description="The application redirects to an attacker-supplied off-site URL without validation. Useful for phishing and bypassing referer-based security.",
                evidence=f"Request URL: {url}\nResponse: {status} Location: {loc}",
                remediation="Validate redirect targets against an allow-list of known internal paths/hosts. Reject absolute URLs to external domains.",
                cwe="CWE-601",
                references=["https://owasp.org/www-community/attacks/Unvalidated_Redirects_and_Forwards_Cheat_Sheet"],
            ))

        return findings
