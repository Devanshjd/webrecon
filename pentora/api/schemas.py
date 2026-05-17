from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict


class OrgOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    slug: str
    plan: str


class UserMe(BaseModel):
    id: str
    email: str
    name: str
    orgs: list[OrgOut]


class TargetIn(BaseModel):
    url: str
    label: str = ""


class TargetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    url: str
    label: str
    verified: bool
    verification_token: str
    schedule: str = "off"
    created_at: datetime


class ScanIn(BaseModel):
    target_id: int
    modules: str = "all"


class FindingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    module: str
    title: str
    severity: str
    target: str
    description: str
    evidence: str
    remediation: str
    cwe: str
    owasp: str
    compliance: list
    references: list


class ScanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    target_id: int
    state: str
    risk_score: float
    modules: str
    started_at: datetime
    finished_at: Optional[datetime] = None
    duration_s: float
    summary: dict
    error: str = ""


class ScanDetail(ScanOut):
    findings: list[FindingOut] = []


class ApiKeyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    key_prefix: str
    created_at: datetime
    last_used_at: Optional[datetime] = None


class ApiKeyCreated(ApiKeyOut):
    key: str  # full key shown ONCE on creation


class CheckoutSession(BaseModel):
    plan: str  # starter|pro|team
