import socket
import ssl
from datetime import datetime, timezone
from urllib.parse import urlparse

from ..core.finding import Finding, Severity
from ..core.module import Module


WEAK_TLS_VERSIONS = {"SSLv2", "SSLv3", "TLSv1", "TLSv1.1"}
WEAK_CIPHER_TOKENS = ("RC4", "3DES", "DES", "MD5", "NULL", "EXPORT", "anon")


class TLSModule(Module):
    name = "tls"
    description = "Inspect TLS certificate, protocol version, and cipher strength."

    async def run(self, target: str) -> list[Finding]:
        findings: list[Finding] = []
        parsed = urlparse(target)
        if parsed.scheme != "https":
            findings.append(Finding(
                module=self.name,
                title="Target is HTTP, not HTTPS",
                severity=Severity.HIGH,
                target=target,
                description="The site is served over plaintext HTTP, exposing all traffic to interception and tampering.",
                evidence=f"URL scheme is '{parsed.scheme}'.",
                remediation="Serve the site over HTTPS with a valid certificate and redirect HTTP to HTTPS.",
                cwe="CWE-319",
            ))
            return findings

        host = parsed.hostname
        port = parsed.port or 443

        ctx = ssl.create_default_context()
        ctx.check_hostname = True
        ctx.verify_mode = ssl.CERT_REQUIRED

        try:
            with socket.create_connection((host, port), timeout=10) as sock:
                with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                    cert = ssock.getpeercert()
                    version = ssock.version()
                    cipher = ssock.cipher()
        except ssl.SSLCertVerificationError as e:
            findings.append(Finding(
                module=self.name,
                title="TLS certificate verification failed",
                severity=Severity.HIGH,
                target=target,
                description="The server certificate is not trusted — expired, self-signed, wrong hostname, or untrusted CA.",
                evidence=str(e),
                remediation="Install a valid certificate from a trusted CA covering the correct hostname.",
                cwe="CWE-295",
            ))
            return findings
        except Exception as e:
            findings.append(Finding(
                module=self.name,
                title="TLS handshake failed",
                severity=Severity.MEDIUM,
                target=target,
                description="Could not complete a TLS handshake against the target.",
                evidence=f"{type(e).__name__}: {e}",
                remediation="Verify the host is reachable on port 443 and a TLS endpoint is configured.",
            ))
            return findings

        not_after = cert.get("notAfter")
        if not_after:
            try:
                expires = datetime.strptime(not_after, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
                days_left = (expires - datetime.now(timezone.utc)).days
                if days_left < 0:
                    sev = Severity.CRITICAL
                    msg = f"Certificate expired {-days_left} day(s) ago."
                elif days_left < 14:
                    sev = Severity.HIGH
                    msg = f"Certificate expires in {days_left} day(s)."
                elif days_left < 30:
                    sev = Severity.MEDIUM
                    msg = f"Certificate expires in {days_left} day(s)."
                else:
                    sev = None
                    msg = ""
                if sev:
                    findings.append(Finding(
                        module=self.name,
                        title="TLS certificate expiring or expired",
                        severity=sev,
                        target=target,
                        description="The TLS certificate is at or near expiration.",
                        evidence=f"notAfter={not_after}; {msg}",
                        remediation="Renew the certificate before expiry and automate renewal (e.g. ACME / Let's Encrypt).",
                        cwe="CWE-295",
                    ))
            except ValueError:
                pass

        if version in WEAK_TLS_VERSIONS:
            findings.append(Finding(
                module=self.name,
                title=f"Weak TLS protocol negotiated: {version}",
                severity=Severity.HIGH,
                target=target,
                description="The server negotiated an obsolete TLS/SSL version known to have cryptographic weaknesses.",
                evidence=f"Negotiated version: {version}",
                remediation="Disable SSLv2/3 and TLS 1.0/1.1. Allow only TLS 1.2+ (prefer TLS 1.3).",
                cwe="CWE-326",
            ))

        if cipher:
            cipher_name = cipher[0]
            if any(tok in cipher_name for tok in WEAK_CIPHER_TOKENS):
                findings.append(Finding(
                    module=self.name,
                    title=f"Weak TLS cipher negotiated: {cipher_name}",
                    severity=Severity.HIGH,
                    target=target,
                    description="A weak/legacy cipher suite was negotiated.",
                    evidence=f"Cipher: {cipher}",
                    remediation="Restrict the cipher list to modern AEAD suites (e.g. AES-GCM, CHACHA20-POLY1305).",
                    cwe="CWE-327",
                ))

        san = cert.get("subjectAltName", ())
        san_names = [v for k, v in san if k == "DNS"]
        findings.append(Finding(
            module=self.name,
            title="TLS endpoint information",
            severity=Severity.INFO,
            target=target,
            description="Observed TLS configuration of the target.",
            evidence=f"version={version}; cipher={cipher[0] if cipher else '?'}; SAN={san_names[:8]}; notAfter={not_after}",
            remediation="N/A — informational.",
        ))

        return findings
