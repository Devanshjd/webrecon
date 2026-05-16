import asyncio
from urllib.parse import urlparse

from ..core.finding import Finding, Severity
from ..core.module import Module


# nmap-style top-100 TCP ports
TOP_100 = [
    7, 9, 13, 21, 22, 23, 25, 26, 37, 53, 79, 80, 81, 88, 106, 110, 111, 113,
    119, 135, 139, 143, 144, 179, 199, 389, 427, 443, 444, 445, 465, 513, 514,
    515, 543, 544, 548, 554, 587, 631, 646, 873, 990, 993, 995, 1025, 1026,
    1027, 1028, 1029, 1110, 1433, 1720, 1723, 1755, 1900, 2000, 2001, 2049,
    2121, 2717, 3000, 3128, 3306, 3389, 3986, 4899, 5000, 5009, 5051, 5060,
    5101, 5190, 5357, 5432, 5631, 5666, 5800, 5900, 6000, 6001, 6646, 7070,
    8000, 8008, 8009, 8080, 8081, 8443, 8888, 9100, 9999, 10000, 27017, 32768,
    49152, 49153, 49154, 49155, 49156, 49157,
]


# Severity for *unexpected* open ports (excluding the host's main web port)
HIGH_INTEREST = {
    21: ("FTP", Severity.MEDIUM),
    22: ("SSH", Severity.LOW),
    23: ("Telnet", Severity.HIGH),
    25: ("SMTP", Severity.LOW),
    111: ("RPCbind", Severity.MEDIUM),
    135: ("MSRPC", Severity.MEDIUM),
    139: ("NetBIOS", Severity.MEDIUM),
    445: ("SMB", Severity.MEDIUM),
    1433: ("MSSQL", Severity.HIGH),
    1521: ("Oracle", Severity.HIGH),
    2049: ("NFS", Severity.HIGH),
    3306: ("MySQL", Severity.HIGH),
    3389: ("RDP", Severity.HIGH),
    5432: ("PostgreSQL", Severity.HIGH),
    5900: ("VNC", Severity.HIGH),
    6379: ("Redis", Severity.HIGH),
    9200: ("Elasticsearch", Severity.HIGH),
    11211: ("Memcached", Severity.HIGH),
    27017: ("MongoDB", Severity.HIGH),
}


class PortScanModule(Module):
    name = "port-scan"
    description = "Async TCP connect scan of the top-100 common ports."

    async def run(self, target: str) -> list[Finding]:
        host = urlparse(target).hostname
        if not host:
            return []

        sem = asyncio.Semaphore(50)

        async def check(port: int):
            async with sem:
                try:
                    fut = asyncio.open_connection(host, port)
                    reader, writer = await asyncio.wait_for(fut, timeout=1.5)
                    writer.close()
                    try:
                        await writer.wait_closed()
                    except Exception:
                        pass
                    return port
                except Exception:
                    return None

        results = await asyncio.gather(*(check(p) for p in TOP_100))
        open_ports = [p for p in results if p]
        findings: list[Finding] = []

        if not open_ports:
            return findings

        # informational summary
        findings.append(Finding(
            module=self.name,
            title=f"Open TCP ports ({len(open_ports)})",
            severity=Severity.INFO,
            target=host,
            description="Ports reachable from this scanner on the target host.",
            evidence=", ".join(str(p) for p in open_ports),
            remediation="Audit each open port. Close anything not needed externally; firewall management interfaces.",
        ))

        for port in open_ports:
            if port in HIGH_INTEREST:
                name, sev = HIGH_INTEREST[port]
                findings.append(Finding(
                    module=self.name,
                    title=f"Exposed service: {name} on port {port}",
                    severity=sev,
                    target=f"{host}:{port}",
                    description=f"The {name} service is reachable over the public network. Many such services should never be internet-exposed.",
                    evidence=f"TCP connect to {host}:{port} succeeded.",
                    remediation=f"If {name} is not required externally, block port {port} at the firewall. If required, enforce strong auth, modern TLS, IP allow-listing, and current patches.",
                    cwe="CWE-668",
                ))

        return findings
