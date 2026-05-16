import asyncio
import secrets
from html import escape as html_escape
from urllib.parse import urlparse, urlencode, parse_qsl, urlunparse

from ..core.finding import Finding, Severity
from ..core.module import Module
from ..core.crawler import discover


class XSSReflectModule(Module):
    name = "xss-reflect"
    description = "Inject a unique tagged probe in each GET param and check for unescaped reflection."

    async def run(self, target: str) -> list[Finding]:
        crawl = await discover(self.client, target, max_pages=6)
        findings: list[Finding] = []

        candidates: list[tuple[str, str]] = []
        for url, params in crawl["param_urls"]:
            for p in params:
                candidates.append((url, p))

        # try root with a generic 'q' param if no params discovered
        if not candidates:
            candidates.append((target.rstrip("/") + "/?q=", "q"))

        sem = asyncio.Semaphore(8)

        async def probe(url: str, param: str):
            token = secrets.token_hex(4)
            payload = f"<wrx{token}>'\"{token}"  # distinct in raw, attribute, and JS contexts
            parsed = urlparse(url)
            qs = dict(parse_qsl(parsed.query, keep_blank_values=True))
            qs[param] = payload
            new = urlunparse(parsed._replace(query=urlencode(qs)))
            async with sem:
                try:
                    r = await self.client.get(new, timeout=12)
                except Exception:
                    return None
            body = r.text or ""
            ct = r.headers.get("content-type", "")
            if "text/html" not in ct.lower():
                return None

            raw_tag = f"<wrx{token}>"
            escaped_tag = html_escape(raw_tag)

            evidence_idx = body.find(raw_tag)
            if evidence_idx != -1:
                snippet = body[max(0, evidence_idx - 60): evidence_idx + 120]
                return ("html", new, param, payload, snippet)

            # attribute / JS context: token appears with unescaped quote nearby
            if token in body and html_escape(payload) not in body:
                # find a context where the raw token sits next to a quote or angle
                idx = body.find(token)
                window = body[max(0, idx - 40): idx + 80]
                if any(c in window for c in ("\"" + token, "'" + token, ">" + token)):
                    return ("attr", new, param, payload, window)
            return None

        results = await asyncio.gather(*(probe(u, p) for u, p in candidates))
        for hit in [r for r in results if r]:
            kind, url, param, payload, snippet = hit
            findings.append(Finding(
                module=self.name,
                title=f"Reflected XSS sink in '{param}' ({kind} context)",
                severity=Severity.HIGH,
                target=url,
                description="Input sent in the named GET parameter is reflected into the HTML response without sufficient encoding. A live XSS payload may execute in the victim's browser.",
                evidence=f"Param: {param}\nPayload: {payload}\nReflection snippet:\n{snippet}",
                remediation="Output-encode user input using context-appropriate escaping (HTML, attribute, JS). Use a templating engine that escapes by default. Add a strict Content-Security-Policy.",
                cwe="CWE-79",
                references=["https://owasp.org/www-community/attacks/xss/"],
            ))

        # POST-body probing: JSON and form
        async def probe_post(ep):
            token = secrets.token_hex(4)
            payload = f"<wrx{token}>'\"{token}"
            keys = ep.get("json_keys") or ep.get("form_keys") or []
            if not keys:
                return None
            body = {k: payload for k in keys}
            async with sem:
                try:
                    if "json_keys" in ep:
                        r = await self.client.post(ep["url"], json=body, timeout=12)
                    else:
                        r = await self.client.post(ep["url"], data=body, timeout=12)
                except Exception:
                    return None
            text = r.text or ""
            raw_tag = f"<wrx{token}>"
            if raw_tag in text:
                idx = text.find(raw_tag)
                return ("html-post", ep["url"], list(keys), payload, text[max(0, idx - 60):idx + 120])
            return None

        post_results = await asyncio.gather(*(probe_post(ep) for ep in crawl.get("post_endpoints", [])))
        for hit in [r for r in post_results if r]:
            kind, url, keys, payload, snippet = hit
            findings.append(Finding(
                module=self.name,
                title=f"Reflected XSS in POST body ({', '.join(keys)})",
                severity=Severity.HIGH,
                target=url,
                description="One of the POST body fields is reflected into the HTML response unencoded.",
                evidence=f"Keys: {keys}\nPayload: {payload}\nReflection: {snippet}",
                remediation="Encode HTML output. Validate input on the server. Add CSP.",
                cwe="CWE-79",
            ))

        return findings
