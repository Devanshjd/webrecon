import asyncio
import re
from urllib.parse import urljoin, urlparse

import httpx

from ..core.finding import Finding, Severity
from ..core.module import Module


TECH_FINGERPRINTS = [
    ("WordPress", re.compile(r"wp-content|wp-includes|/wp-json", re.I)),
    ("Drupal", re.compile(r'name="Generator" content="Drupal', re.I)),
    ("Joomla", re.compile(r'name="generator" content="Joomla', re.I)),
    ("Django", re.compile(r"csrfmiddlewaretoken", re.I)),
    ("Laravel", re.compile(r"laravel_session", re.I)),
    ("Next.js", re.compile(r"__NEXT_DATA__", re.I)),
    ("React", re.compile(r"data-reactroot|react-dom", re.I)),
    ("Vue", re.compile(r"data-v-[a-f0-9]{8}", re.I)),
    ("jQuery", re.compile(r"jquery(?:-|\.)\d", re.I)),
]

HEADER_FINGERPRINTS = [
    ("X-Powered-By", "x-powered-by"),
    ("Server", "server"),
    ("X-AspNet-Version", "x-aspnet-version"),
    ("X-Generator", "x-generator"),
]


class ReconModule(Module):
    name = "recon"
    description = "Passive recon: DNS, subdomains (crt.sh), robots.txt, tech fingerprint."

    async def run(self, target: str) -> list[Finding]:
        findings: list[Finding] = []
        parsed = urlparse(target)
        host = parsed.hostname or ""

        # 1. DNS records
        dns_evidence = await self._dns_lookup(host)
        if dns_evidence:
            findings.append(Finding(
                module=self.name,
                title=f"DNS records for {host}",
                severity=Severity.INFO,
                target=target,
                description="Public DNS records observed for the target.",
                evidence=dns_evidence,
                remediation="N/A — informational.",
            ))

        # 2. Subdomain enumeration via crt.sh (passive)
        subs = await self._crt_sh(host)
        if subs:
            sample = ", ".join(sorted(subs)[:20])
            findings.append(Finding(
                module=self.name,
                title=f"Subdomains discovered via certificate transparency ({len(subs)})",
                severity=Severity.INFO,
                target=target,
                description="Subdomains were extracted from publicly issued TLS certificates (crt.sh).",
                evidence=f"Found {len(subs)} unique names. Sample: {sample}{'...' if len(subs) > 20 else ''}",
                remediation="Audit each subdomain. Decommission unused ones (subdomain takeover risk).",
                references=["https://crt.sh/"],
            ))

        # 3. robots.txt
        robots_url = urljoin(target, "/robots.txt")
        try:
            r = await self.client.get(robots_url)
            if r.status_code == 200 and r.text.strip():
                disallow = [ln.strip() for ln in r.text.splitlines() if ln.lower().startswith("disallow:")]
                if disallow:
                    findings.append(Finding(
                        module=self.name,
                        title="robots.txt reveals sensitive paths",
                        severity=Severity.LOW,
                        target=robots_url,
                        description="robots.txt enumerates disallowed paths — useful recon for attackers.",
                        evidence="\n".join(disallow[:30]),
                        remediation="Avoid listing sensitive paths in robots.txt. Protect them with auth instead.",
                        cwe="CWE-200",
                    ))
        except Exception:
            pass

        # 4. Sensitive file exposure (light)
        sensitive_files = ["/.env", "/.git/config", "/.DS_Store", "/backup.zip", "/web.config", "/phpinfo.php"]
        exposures = await self._check_sensitive_files(target, sensitive_files)
        for url, status, snippet in exposures:
            findings.append(Finding(
                module=self.name,
                title=f"Sensitive file exposed: {url.split('/')[-1]}",
                severity=Severity.HIGH,
                target=url,
                description="A file that typically contains secrets or internal config is publicly accessible.",
                evidence=f"HTTP {status} — first bytes: {snippet[:120]!r}",
                remediation="Remove the file from the web root and block by web server config.",
                cwe="CWE-538",
            ))

        # 5. Tech fingerprint from homepage
        try:
            r = await self.client.get(target)
            techs = self._fingerprint(r)
            if techs:
                findings.append(Finding(
                    module=self.name,
                    title="Technology fingerprint",
                    severity=Severity.INFO,
                    target=target,
                    description="Detected web technologies based on HTML markers and response headers.",
                    evidence=", ".join(sorted(techs)),
                    remediation="Reduce fingerprintable surface where feasible (remove version banners).",
                ))
        except Exception:
            pass

        return findings

    async def _dns_lookup(self, host: str) -> str:
        try:
            import dns.resolver
        except ImportError:
            return ""
        out = []
        for rtype in ("A", "AAAA", "MX", "TXT", "NS"):
            try:
                answers = await asyncio.to_thread(dns.resolver.resolve, host, rtype, lifetime=5)
                vals = [a.to_text() for a in answers]
                out.append(f"{rtype}: {', '.join(vals[:5])}")
            except Exception:
                pass
        return "\n".join(out)

    async def _crt_sh(self, host: str) -> set[str]:
        try:
            r = await self.client.get(f"https://crt.sh/?q=%25.{host}&output=json", timeout=15)
            if r.status_code != 200:
                return set()
            data = r.json()
            names: set[str] = set()
            for entry in data:
                val = entry.get("name_value", "")
                for n in val.splitlines():
                    n = n.strip().lower().lstrip("*.")
                    if n.endswith(host) and n != host:
                        names.add(n)
            return names
        except Exception:
            return set()

    async def _check_sensitive_files(self, base: str, paths: list[str]):
        results = []
        async def check(p):
            url = urljoin(base, p)
            try:
                r = await self.client.get(url, timeout=8)
                if r.status_code == 200 and len(r.content) > 0 and "<html" not in r.text[:200].lower():
                    return (url, r.status_code, r.text[:200])
            except Exception:
                pass
            return None
        outs = await asyncio.gather(*(check(p) for p in paths))
        return [o for o in outs if o]

    def _fingerprint(self, resp: httpx.Response) -> set[str]:
        techs: set[str] = set()
        body = resp.text[:50000]
        for name, pat in TECH_FINGERPRINTS:
            if pat.search(body):
                techs.add(name)
        for label, h in HEADER_FINGERPRINTS:
            v = resp.headers.get(h)
            if v:
                techs.add(f"{label}={v}")
        return techs
