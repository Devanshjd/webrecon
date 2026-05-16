from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Any


class Severity(str, Enum):
    CRITICAL = "Critical"
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    INFO = "Info"

    @property
    def score(self) -> float:
        return {
            "Critical": 9.5,
            "High": 7.5,
            "Medium": 5.0,
            "Low": 2.5,
            "Info": 0.0,
        }[self.value]

    @property
    def color(self) -> str:
        return {
            "Critical": "#b30000",
            "High": "#e35d00",
            "Medium": "#d4a000",
            "Low": "#3a7ad4",
            "Info": "#666",
        }[self.value]


@dataclass
class Finding:
    module: str
    title: str
    severity: Severity
    target: str
    description: str
    evidence: str = ""
    remediation: str = ""
    references: list[str] = field(default_factory=list)
    cwe: str = ""
    owasp: str = ""               # filled in by Scanner from CWE
    compliance: list[str] = field(default_factory=list)  # SOC2 / ISO / PCI / HIPAA tags

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["severity"] = self.severity.value
        return d

    def fingerprint(self) -> str:
        """Stable identity for diffing across scans."""
        import hashlib
        key = f"{self.module}|{self.title}|{self.target}".encode()
        return hashlib.sha1(key).hexdigest()[:16]
