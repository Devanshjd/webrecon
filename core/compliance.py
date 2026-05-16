"""Map CWE → OWASP Top 10 (2021) and high-level compliance frameworks."""

# CWE → OWASP Top 10 2021 category
CWE_TO_OWASP = {
    "CWE-79":  "A03:2021 — Injection",
    "CWE-89":  "A03:2021 — Injection",
    "CWE-77":  "A03:2021 — Injection",
    "CWE-78":  "A03:2021 — Injection",
    "CWE-94":  "A03:2021 — Injection",
    "CWE-200": "A01:2021 — Broken Access Control",
    "CWE-201": "A01:2021 — Broken Access Control",
    "CWE-538": "A01:2021 — Broken Access Control",
    "CWE-552": "A01:2021 — Broken Access Control",
    "CWE-668": "A01:2021 — Broken Access Control",
    "CWE-601": "A01:2021 — Broken Access Control",
    "CWE-1021":"A05:2021 — Security Misconfiguration",
    "CWE-693": "A05:2021 — Security Misconfiguration",
    "CWE-942": "A05:2021 — Security Misconfiguration",
    "CWE-430": "A05:2021 — Security Misconfiguration",
    "CWE-614": "A05:2021 — Security Misconfiguration",
    "CWE-1004":"A05:2021 — Security Misconfiguration",
    "CWE-352": "A01:2021 — Broken Access Control",
    "CWE-319": "A02:2021 — Cryptographic Failures",
    "CWE-326": "A02:2021 — Cryptographic Failures",
    "CWE-327": "A02:2021 — Cryptographic Failures",
    "CWE-295": "A02:2021 — Cryptographic Failures",
}

# OWASP category → relevant compliance controls (illustrative — high-level)
OWASP_TO_COMPLIANCE = {
    "A01:2021 — Broken Access Control":  ["SOC2 CC6.1", "ISO 27001 A.9.4", "PCI 7.1", "HIPAA 164.312(a)"],
    "A02:2021 — Cryptographic Failures": ["SOC2 CC6.7", "ISO 27001 A.10.1", "PCI 4.1", "HIPAA 164.312(e)"],
    "A03:2021 — Injection":              ["SOC2 CC7.1", "ISO 27001 A.14.2", "PCI 6.5.1"],
    "A05:2021 — Security Misconfiguration": ["SOC2 CC7.1", "ISO 27001 A.12.1", "PCI 2.2"],
}


def enrich(cwe: str) -> tuple[str, list[str]]:
    """Return (owasp_category, [compliance_controls]) for a CWE id, or ('', []) if unknown."""
    owasp = CWE_TO_OWASP.get(cwe, "")
    controls = OWASP_TO_COMPLIANCE.get(owasp, []) if owasp else []
    return owasp, controls
