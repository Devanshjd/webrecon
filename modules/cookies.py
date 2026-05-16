from ..core.finding import Finding, Severity
from ..core.module import Module


class CookieFlagsModule(Module):
    name = "cookies"
    description = "Check Set-Cookie flags (Secure, HttpOnly, SameSite)."

    async def run(self, target: str) -> list[Finding]:
        findings: list[Finding] = []
        resp = await self.client.get(target)

        set_cookies = resp.headers.get_list("set-cookie") if hasattr(resp.headers, "get_list") else resp.headers.get_all("set-cookie") if hasattr(resp.headers, "get_all") else [resp.headers["set-cookie"]] if "set-cookie" in resp.headers else []

        if not set_cookies:
            return findings

        is_https = str(resp.url).startswith("https://")

        for raw in set_cookies:
            name = raw.split("=", 1)[0].strip()
            lower = raw.lower()
            problems = []

            if is_https and "secure" not in lower:
                problems.append(("Cookie missing Secure flag", Severity.MEDIUM, "Set the Secure flag so the cookie is only sent over HTTPS.", "CWE-614"))
            if "httponly" not in lower:
                problems.append(("Cookie missing HttpOnly flag", Severity.MEDIUM, "Set HttpOnly so JavaScript cannot read the cookie (mitigates XSS theft).", "CWE-1004"))
            if "samesite" not in lower:
                problems.append(("Cookie missing SameSite attribute", Severity.LOW, "Set SameSite=Lax or Strict to mitigate CSRF.", "CWE-352"))

            for title, sev, fix, cwe in problems:
                findings.append(Finding(
                    module=self.name,
                    title=f"{title}: {name}",
                    severity=sev,
                    target=str(resp.url),
                    description=f"Cookie '{name}' is set without a security flag.",
                    evidence=raw[:200],
                    remediation=fix,
                    cwe=cwe,
                    references=["https://developer.mozilla.org/en-US/docs/Web/HTTP/Cookies"],
                ))

        return findings
