from ..core.finding import Finding, Severity
from ..core.module import Module


class CORSModule(Module):
    name = "cors"
    description = "Detect permissive or reflected Access-Control-Allow-Origin (with credentials)."

    async def run(self, target: str) -> list[Finding]:
        findings: list[Finding] = []
        attacker = "https://evil.example"

        # 1. Reflection test: arbitrary Origin echoed back
        try:
            r = await self.client.get(target, headers={"Origin": attacker})
            acao = r.headers.get("access-control-allow-origin", "")
            acac = r.headers.get("access-control-allow-credentials", "").lower()

            if acao == attacker:
                sev = Severity.HIGH if acac == "true" else Severity.MEDIUM
                findings.append(Finding(
                    module=self.name,
                    title="CORS reflects arbitrary Origin" + (" with credentials" if acac == "true" else ""),
                    severity=sev,
                    target=str(r.url),
                    description="The server echoes any Origin in Access-Control-Allow-Origin. Combined with `Allow-Credentials: true`, this lets any site read authenticated responses.",
                    evidence=f"Sent Origin: {attacker}\nACAO: {acao}\nACAC: {acac or '(unset)'}",
                    remediation="Validate the Origin header against an allow-list. Never reflect arbitrary origins, especially with credentials.",
                    cwe="CWE-942",
                    references=["https://portswigger.net/web-security/cors"],
                ))
            elif acao == "*":
                sev = Severity.HIGH if acac == "true" else Severity.LOW
                findings.append(Finding(
                    module=self.name,
                    title="CORS wildcard origin" + (" with credentials (invalid)" if acac == "true" else ""),
                    severity=sev,
                    target=str(r.url),
                    description="Access-Control-Allow-Origin is `*`. Combined with Allow-Credentials it is invalid per spec but some clients/proxies still honor it.",
                    evidence=f"ACAO: {acao}\nACAC: {acac or '(unset)'}",
                    remediation="Restrict ACAO to specific trusted origins. Do not use `*` for endpoints that return user data.",
                    cwe="CWE-942",
                ))

        except Exception as e:
            findings.append(Finding(
                module=self.name,
                title="CORS probe error",
                severity=Severity.INFO,
                target=target,
                description="Could not complete CORS probe.",
                evidence=f"{type(e).__name__}: {e}",
                remediation="N/A — informational.",
            ))

        # 2. null Origin test
        try:
            r = await self.client.get(target, headers={"Origin": "null"})
            acao = r.headers.get("access-control-allow-origin", "")
            acac = r.headers.get("access-control-allow-credentials", "").lower()
            if acao == "null":
                findings.append(Finding(
                    module=self.name,
                    title="CORS accepts null Origin" + (" with credentials" if acac == "true" else ""),
                    severity=Severity.HIGH if acac == "true" else Severity.MEDIUM,
                    target=str(r.url),
                    description="The server accepts `Origin: null`. Attackers can produce a null origin from sandboxed iframes or local files.",
                    evidence=f"ACAO: {acao}\nACAC: {acac or '(unset)'}",
                    remediation="Reject `null` origin. Validate against an explicit allow-list.",
                    cwe="CWE-942",
                ))
        except Exception:
            pass

        return findings
