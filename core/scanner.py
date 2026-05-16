import asyncio
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from rich.console import Console

from .auth import AuthConfig, perform_login
from .compliance import enrich
from .finding import Finding
from .httpclient import AuditLog, make_client
from .module import Module


@dataclass
class ScanResult:
    target: str
    findings: list[Finding] = field(default_factory=list)
    duration_s: float = 0.0
    modules_run: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @property
    def risk_score(self) -> float:
        if not self.findings:
            return 0.0
        return max(f.severity.score for f in self.findings)


class Scanner:
    def __init__(
        self,
        target: str,
        modules: list[type[Module]],
        timeout: float = 15.0,
        rate_limit: float = 8.0,
        audit_path: Optional[Path] = None,
        parallel: bool = True,
        auth: Optional[AuthConfig] = None,
    ):
        self.target = target
        self.module_classes = modules
        self.timeout = timeout
        self.rate_limit = rate_limit
        self.audit_path = audit_path
        self.parallel = parallel
        self.auth = auth
        self.console = Console()

    async def run(self) -> ScanResult:
        result = ScanResult(target=self.target)
        start = time.perf_counter()
        audit = AuditLog(self.audit_path)

        async with make_client(self.timeout, self.rate_limit, audit, self.auth) as client:
            if self.auth and self.auth.login_url:
                ok, msg = await perform_login(client, self.auth)
                if not ok:
                    result.errors.append(f"login: {msg}")

            async def run_one(mcls: type[Module]):
                module = mcls(client)
                try:
                    findings = await module.run(self.target)
                    return mcls.name, findings, None
                except Exception as e:
                    return mcls.name, [], f"{mcls.name}: {e!r}"

            if self.parallel:
                outputs = await asyncio.gather(*(run_one(m) for m in self.module_classes))
            else:
                outputs = [await run_one(m) for m in self.module_classes]

            for name, findings, err in outputs:
                if err:
                    result.errors.append(err)
                result.modules_run.append(name)
                if findings:
                    result.findings.extend(findings)

        audit.close()

        for f in result.findings:
            owasp, controls = enrich(f.cwe)
            f.owasp = owasp
            f.compliance = controls

        result.duration_s = round(time.perf_counter() - start, 2)
        return result
