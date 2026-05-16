from ..core.finding import Finding, Severity
from ..core.module import Module


CHECKS = [
    {
        "header": "Strict-Transport-Security",
        "severity": Severity.MEDIUM,
        "title": "Missing HSTS header",
        "desc": "Strict-Transport-Security forces browsers to use HTTPS, preventing downgrade and SSL-stripping attacks.",
        "fix": "Add `Strict-Transport-Security: max-age=31536000; includeSubDomains` to all HTTPS responses.",
        "cwe": "CWE-319",
    },
    {
        "header": "Content-Security-Policy",
        "severity": Severity.MEDIUM,
        "title": "Missing Content-Security-Policy",
        "desc": "CSP restricts which sources the browser may load scripts, styles, and other resources from. Its absence widens the impact of XSS.",
        "fix": "Define a CSP starting with `default-src 'self'` and tighten progressively.",
        "cwe": "CWE-693",
    },
    {
        "header": "X-Frame-Options",
        "severity": Severity.LOW,
        "title": "Missing X-Frame-Options (clickjacking)",
        "desc": "Without X-Frame-Options or a CSP frame-ancestors directive the page can be embedded in an iframe and used for clickjacking.",
        "fix": "Send `X-Frame-Options: DENY` or `Content-Security-Policy: frame-ancestors 'none'`.",
        "cwe": "CWE-1021",
    },
    {
        "header": "X-Content-Type-Options",
        "severity": Severity.LOW,
        "title": "Missing X-Content-Type-Options",
        "desc": "Without `nosniff` browsers may MIME-sniff responses, enabling some XSS variants.",
        "fix": "Send `X-Content-Type-Options: nosniff`.",
        "cwe": "CWE-430",
    },
    {
        "header": "Referrer-Policy",
        "severity": Severity.LOW,
        "title": "Missing Referrer-Policy",
        "desc": "A permissive referrer policy can leak sensitive URLs (with tokens, IDs) to third parties.",
        "fix": "Send `Referrer-Policy: strict-origin-when-cross-origin` or stricter.",
        "cwe": "CWE-200",
    },
    {
        "header": "Permissions-Policy",
        "severity": Severity.INFO,
        "title": "Missing Permissions-Policy",
        "desc": "Permissions-Policy controls which browser features (camera, geolocation, etc.) the page and its iframes may use.",
        "fix": "Send a Permissions-Policy restricting unused features.",
        "cwe": "",
    },
]


class SecurityHeadersModule(Module):
    name = "headers"
    description = "Check for missing or weak HTTP security response headers."

    async def run(self, target: str) -> list[Finding]:
        findings: list[Finding] = []
        resp = await self.client.get(target)
        headers = {k.lower(): v for k, v in resp.headers.items()}

        for check in CHECKS:
            if check["header"].lower() not in headers:
                findings.append(Finding(
                    module=self.name,
                    title=check["title"],
                    severity=check["severity"],
                    target=str(resp.url),
                    description=check["desc"],
                    evidence=f"Response from {resp.url} did not include '{check['header']}'.",
                    remediation=check["fix"],
                    cwe=check["cwe"],
                    references=["https://owasp.org/www-project-secure-headers/"],
                ))

        server = headers.get("server", "")
        powered = headers.get("x-powered-by", "")
        if server or powered:
            findings.append(Finding(
                module=self.name,
                title="Server software disclosed in headers",
                severity=Severity.INFO,
                target=str(resp.url),
                description="Server / X-Powered-By headers reveal backend technology, easing targeted attacks.",
                evidence=f"Server: {server!r}  X-Powered-By: {powered!r}",
                remediation="Remove or obfuscate these headers at your web server / reverse-proxy layer.",
                cwe="CWE-200",
            ))

        return findings
