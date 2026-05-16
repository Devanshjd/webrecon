import asyncio
import re
import time
from urllib.parse import urlparse, urlencode, parse_qsl, urlunparse

from ..core.finding import Finding, Severity
from ..core.module import Module
from ..core.crawler import discover


SQL_ERROR_PATTERNS = [
    re.compile(r"you have an error in your sql syntax", re.I),
    re.compile(r"warning.*?\bmysqli?_", re.I),
    re.compile(r"unclosed quotation mark after the character string", re.I),
    re.compile(r"quoted string not properly terminated", re.I),
    re.compile(r"sqlstate\[\d+\]", re.I),
    re.compile(r"psql:.*?error", re.I),
    re.compile(r"pg_query\(\)", re.I),
    re.compile(r"ORA-\d{5}", re.I),
    re.compile(r"sqlite_(?:error|step|exec)", re.I),
    re.compile(r"odbc.*?sql server", re.I),
    re.compile(r"microsoft.*?odbc.*?sql", re.I),
    re.compile(r"syntax error at or near", re.I),
]

DELAY_S = 4  # detection threshold
TIME_PAYLOADS = [
    f"' OR SLEEP({DELAY_S})-- -",          # MySQL
    f"';WAITFOR DELAY '0:0:{DELAY_S}'-- -", # MSSQL
    f"' OR pg_sleep({DELAY_S})-- -",       # PostgreSQL
]


class SQLiBasicModule(Module):
    name = "sqli-basic"
    description = "Basic SQL injection check: error-based single-quote and time-based delay payloads."

    async def run(self, target: str) -> list[Finding]:
        crawl = await discover(self.client, target, max_pages=6)
        findings: list[Finding] = []

        candidates: list[tuple[str, str]] = []
        for url, params in crawl["param_urls"]:
            for p in params:
                candidates.append((url, p))

        sem = asyncio.Semaphore(4)

        async def baseline_time(url: str) -> float:
            t0 = time.perf_counter()
            try:
                await self.client.get(url, timeout=15)
            except Exception:
                return -1
            return time.perf_counter() - t0

        async def send(url: str, param: str, value: str, timeout: float = 15.0):
            parsed = urlparse(url)
            qs = dict(parse_qsl(parsed.query, keep_blank_values=True))
            qs[param] = value
            new = urlunparse(parsed._replace(query=urlencode(qs)))
            t0 = time.perf_counter()
            try:
                r = await self.client.get(new, timeout=timeout)
                return new, r, time.perf_counter() - t0
            except Exception:
                return new, None, time.perf_counter() - t0

        async def probe(url: str, param: str):
            results = []
            async with sem:
                # error-based: append a single quote
                err_new, err_r, _ = await send(url, param, "wrx'sqltest")
                if err_r is not None:
                    for pat in SQL_ERROR_PATTERNS:
                        m = pat.search(err_r.text or "")
                        if m:
                            results.append(("error", err_new, param, "wrx'sqltest", m.group(0)[:200]))
                            break

                # time-based: only if no error finding
                if not results:
                    base = await baseline_time(url)
                    if base < 0 or base > DELAY_S - 1:
                        return results  # site already slow, skip
                    for payload in TIME_PAYLOADS:
                        new_url, r, elapsed = await send(url, param, payload, timeout=DELAY_S + 6)
                        if r is not None and elapsed >= DELAY_S - 0.5 and elapsed - base >= DELAY_S - 1:
                            results.append(("time", new_url, param, payload, f"baseline={base:.2f}s payload_time={elapsed:.2f}s"))
                            break
            return results

        nested = await asyncio.gather(*(probe(u, p) for u, p in candidates))
        for results in nested:
            for kind, url, param, payload, evidence in results:
                findings.append(Finding(
                    module=self.name,
                    title=f"Possible SQL injection in '{param}' ({kind}-based)",
                    severity=Severity.CRITICAL if kind == "time" else Severity.HIGH,
                    target=url,
                    description="The parameter appears to be concatenated into a SQL query without parameterization. An attacker can extract or modify database contents.",
                    evidence=f"Param: {param}\nPayload: {payload}\nEvidence: {evidence}",
                    remediation="Use parameterized queries / prepared statements. Never concatenate untrusted input into SQL. Apply least-privilege DB credentials.",
                    cwe="CWE-89",
                    references=["https://owasp.org/www-community/attacks/SQL_Injection"],
                ))

        # POST-body error-based probing (single quote in each key)
        async def probe_post(ep):
            keys = ep.get("json_keys") or ep.get("form_keys") or []
            if not keys:
                return None
            body = {k: "wrx'sqltest" for k in keys}
            async with sem:
                try:
                    if "json_keys" in ep:
                        r = await self.client.post(ep["url"], json=body, timeout=12)
                    else:
                        r = await self.client.post(ep["url"], data=body, timeout=12)
                except Exception:
                    return None
            text = r.text or ""
            for pat in SQL_ERROR_PATTERNS:
                m = pat.search(text)
                if m:
                    return (ep["url"], list(keys), m.group(0)[:200])
            return None

        post_results = await asyncio.gather(*(probe_post(ep) for ep in crawl.get("post_endpoints", [])))
        for hit in [r for r in post_results if r]:
            url, keys, ev = hit
            findings.append(Finding(
                module=self.name,
                title=f"Possible SQL injection in POST body ({', '.join(keys)})",
                severity=Severity.HIGH,
                target=url,
                description="A POST body field appears to be concatenated into a SQL query.",
                evidence=f"Keys: {keys}\nPayload sent: \"wrx'sqltest\" in each\nMatched error: {ev}",
                remediation="Use parameterized queries. Validate body fields server-side.",
                cwe="CWE-89",
            ))

        return findings
