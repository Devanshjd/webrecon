import asyncio
import hashlib
import secrets
from urllib.parse import urljoin

from ..core.finding import Finding, Severity
from ..core.module import Module


WORDLIST = [
    ".env", ".git/config", ".git/HEAD", ".gitignore", ".htaccess", ".svn/entries",
    ".DS_Store", ".vscode/settings.json", ".idea/workspace.xml",
    "admin", "admin/", "admin/login", "administrator", "wp-admin/",
    "login", "signin", "register", "logout",
    "api", "api/", "api/v1", "api/v2", "api/docs", "swagger", "swagger-ui",
    "swagger.json", "swagger.yaml", "openapi.json", "openapi.yaml",
    "graphql", "graphiql",
    "backup", "backup.zip", "backup.tar.gz", "backup.sql", "dump.sql", "db.sql",
    "config", "config.php", "config.json", "config.yml", "settings.py",
    "phpinfo.php", "info.php", "test.php",
    "robots.txt", "sitemap.xml", "humans.txt", "security.txt", ".well-known/security.txt",
    "debug", "debug/", "debug.log", "errors.log", "access.log",
    "console", "phpmyadmin/", "pma/", "adminer.php",
    "server-status", "server-info", "metrics", "actuator", "actuator/health", "actuator/env",
    "uploads/", "files/", "tmp/", "temp/",
    "old", "backup_old", "test", "dev", "staging",
    "wp-config.php", "wp-config.php.bak", "web.config", "appsettings.json",
    "_next/static", ".next/",
]

SENSITIVE_PATTERNS = (".env", ".git", ".sql", ".bak", ".zip", "config", "phpinfo", "actuator/env", "wp-config", "appsettings", "dump", "backup")


def _fingerprint(body: bytes) -> str:
    """Cheap content fingerprint of the first ~2KB."""
    return hashlib.sha1(body[:2048]).hexdigest()


class DirBustModule(Module):
    name = "dirbust"
    description = "Probe a curated wordlist of common paths and sensitive files (with SPA-fallthrough baseline)."

    async def _baselines(self, target: str) -> list[tuple[int, int, str]]:
        """Fetch 2 random nonexistent paths to learn what 'not found' looks like."""
        out = []
        base = target.rstrip("/") + "/"
        for _ in range(2):
            url = base + "wrx404-" + secrets.token_hex(6)
            try:
                r = await self.client.get(url, timeout=10)
                out.append((r.status_code, len(r.content), _fingerprint(r.content)))
            except Exception:
                pass
        return out

    def _looks_like_baseline(self, status: int, length: int, fp: str, baselines) -> bool:
        for b_status, b_len, b_fp in baselines:
            if status != b_status:
                continue
            if fp == b_fp:
                return True
            # length within 10% (covers SPAs that inject the path into <title>)
            if b_len > 0 and abs(length - b_len) / max(b_len, 1) < 0.10:
                return True
        return False

    async def run(self, target: str) -> list[Finding]:
        baselines = await self._baselines(target)
        sem = asyncio.Semaphore(10)

        async def probe(path: str):
            url = urljoin(target.rstrip("/") + "/", path)
            async with sem:
                try:
                    r = await self.client.get(url, timeout=10)
                except Exception:
                    return None
            status = r.status_code
            if status not in (200, 201, 204, 301, 302, 401, 403):
                return None
            ct = r.headers.get("content-type", "")
            length = len(r.content)
            fp = _fingerprint(r.content)

            # SPA / catch-all detector: matches the random-404 baseline
            if status in (200, 201) and self._looks_like_baseline(status, length, fp, baselines):
                return None

            # legacy text-based 404 fallback
            looks_like_404_html = status == 200 and "text/html" in ct and any(
                t in r.text.lower()[:500] for t in ("not found", "page does not exist", "404 error")
            )
            if looks_like_404_html:
                return None
            return (url, status, ct, length, r.text[:200])

        results = await asyncio.gather(*(probe(p) for p in WORDLIST))
        results = [r for r in results if r]

        findings: list[Finding] = []
        baseline_note = ""
        if baselines:
            b_summary = ", ".join(f"{s}/{l}b" for s, l, _ in baselines)
            baseline_note = f" Baseline (random nonexistent path): {b_summary}."

        for url, status, ct, length, head in results:
            path = url[len(target.rstrip("/")):]
            is_sensitive = any(tok in path.lower() for tok in SENSITIVE_PATTERNS)
            if status in (200, 201) and is_sensitive:
                sev = Severity.HIGH
                title = f"Sensitive file/path exposed: {path}"
            elif status in (200, 201):
                sev = Severity.LOW
                title = f"Path accessible: {path}"
            elif status in (401, 403):
                sev = Severity.INFO
                title = f"Path exists but is protected ({status}): {path}"
            elif status in (301, 302):
                sev = Severity.INFO
                title = f"Path redirects ({status}): {path}"
            else:
                continue

            findings.append(Finding(
                module=self.name,
                title=title,
                severity=sev,
                target=url,
                description="Path discovered via wordlist probing." + (" Content suggests sensitive material." if is_sensitive else "") + baseline_note,
                evidence=f"HTTP {status}  {length} bytes  ct={ct}\nfirst bytes: {head!r}",
                remediation="Remove or relocate the file; deny access via web server config; ensure no secrets are committed to web roots.",
                cwe="CWE-538" if is_sensitive else "CWE-552",
                references=["https://owasp.org/www-community/Improper_Error_Handling"],
            ))

        return findings
