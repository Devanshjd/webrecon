from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..db import get_db
from ..deps import current_org
from ..services.scan_runner import run_scan

router = APIRouter(prefix="/scans", tags=["scans"])


PLAN_MONTHLY_LIMIT = {"free": 5, "starter": 30, "pro": -1, "team": -1}  # -1 = unlimited
FREE_MODULES = {"recon", "headers", "cookies", "tls", "cors", "port-scan"}  # no active probing on free


@router.get("", response_model=list[schemas.ScanOut])
def list_scans(org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    rows = (
        db.query(models.Scan)
        .join(models.Target, models.Target.id == models.Scan.target_id)
        .filter(models.Target.org_id == org.id)
        .order_by(models.Scan.id.desc())
        .limit(100)
        .all()
    )
    return rows


@router.post("", response_model=schemas.ScanOut)
def create_scan(body: schemas.ScanIn, bg: BackgroundTasks,
                org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    t = db.get(models.Target, body.target_id)
    if not t or t.org_id != org.id:
        raise HTTPException(404, "target not found")
    if not t.verified:
        raise HTTPException(403, "target not verified — add DNS TXT or /.well-known file and verify first")

    # plan limits
    limit = PLAN_MONTHLY_LIMIT.get(org.plan, 5)
    if limit > 0:
        from datetime import datetime, timedelta
        used = (
            db.query(models.Scan)
            .join(models.Target, models.Target.id == models.Scan.target_id)
            .filter(
                models.Target.org_id == org.id,
                models.Scan.started_at >= datetime.utcnow() - timedelta(days=30),
            )
            .count()
        )
        if used >= limit:
            raise HTTPException(403, f"scan limit reached: {used}/{limit} this month on plan '{org.plan}'. Upgrade for more.")

    # plan module gating for free
    modules = body.modules
    if org.plan == "free" and modules == "all":
        modules = ",".join(sorted(FREE_MODULES))
    elif org.plan == "free":
        requested = [m.strip() for m in modules.split(",")]
        bad = [m for m in requested if m not in FREE_MODULES]
        if bad:
            raise HTTPException(403, f"modules {bad} require a paid plan")

    s = models.Scan(target_id=t.id, modules=modules, state="queued")
    db.add(s)
    db.commit()
    db.refresh(s)
    bg.add_task(run_scan, s.id)
    return s


@router.get("/{scan_id}", response_model=schemas.ScanDetail)
def get_scan(scan_id: int, org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    s = db.get(models.Scan, scan_id)
    if not s or s.target.org_id != org.id:
        raise HTTPException(404)
    return s


@router.get("/{scan_id}/export")
def export_scan(scan_id: int, fmt: str = "json",
                org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    """fmt: json | burp | markdown"""
    from fastapi.responses import Response
    s = db.get(models.Scan, scan_id)
    if not s or s.target.org_id != org.id:
        raise HTTPException(404)

    if fmt == "json":
        import json as _json
        payload = {
            "target": s.target.url,
            "scan_id": s.id,
            "risk_score": s.risk_score,
            "duration_s": s.duration_s,
            "summary": s.summary,
            "findings": [
                {
                    "module": f.module, "title": f.title, "severity": f.severity,
                    "target": f.target, "description": f.description,
                    "evidence": f.evidence, "remediation": f.remediation,
                    "cwe": f.cwe, "owasp": f.owasp, "compliance": f.compliance,
                    "references": f.references,
                } for f in s.findings
            ],
        }
        return Response(_json.dumps(payload, indent=2), media_type="application/json",
                        headers={"Content-Disposition": f'attachment; filename="pentora-scan-{s.id}.json"'})

    if fmt == "burp":
        import json as _json
        from urllib.parse import urlparse
        sev_map = {"Critical": "High", "High": "High", "Medium": "Medium", "Low": "Low", "Info": "Information"}
        issues = []
        for f in s.findings:
            u = urlparse(f.target)
            issues.append({
                "name": f.title,
                "severity": sev_map.get(f.severity, "Information"),
                "confidence": "Firm",
                "host": f"{u.scheme}://{u.netloc}",
                "path": u.path or "/",
                "issue_background": f.description,
                "issue_detail": f.evidence,
                "remediation_background": f.remediation,
                "vulnerability_classifications": [f.cwe] if f.cwe else [],
                "references": f.references,
            })
        payload = {"scanner": "pentora", "target": s.target.url, "issues": issues}
        return Response(_json.dumps(payload, indent=2), media_type="application/json",
                        headers={"Content-Disposition": f'attachment; filename="pentora-scan-{s.id}.burp.json"'})

    if fmt == "markdown":
        sev_order = ["Critical", "High", "Medium", "Low", "Info"]
        lines = [
            f"# Pentora scan #{s.id}",
            f"- **Target**: {s.target.url}",
            f"- **Risk score**: {s.risk_score}/10",
            f"- **Duration**: {s.duration_s}s",
            f"- **Summary**: " + " · ".join(f"{k}={s.summary.get(k, 0)}" for k in sev_order),
            "",
            "## Findings",
            "",
        ]
        ordered = sorted(s.findings, key=lambda f: sev_order.index(f.severity) if f.severity in sev_order else 99)
        for f in ordered:
            lines.append(f"### [{f.severity}] {f.title}")
            lines.append(f"**Module:** `{f.module}`  **Target:** `{f.target}`")
            if f.cwe: lines.append(f"**CWE:** {f.cwe}  **OWASP:** {f.owasp}")
            if f.compliance: lines.append(f"**Compliance:** {', '.join(f.compliance)}")
            lines.append("")
            lines.append(f.description)
            if f.evidence:
                lines.append("\n```\n" + f.evidence + "\n```")
            lines.append(f"\n**Fix:** {f.remediation}\n")
            lines.append("---\n")
        body = "\n".join(lines)
        return Response(body, media_type="text/markdown",
                        headers={"Content-Disposition": f'attachment; filename="pentora-scan-{s.id}.md"'})

    raise HTTPException(400, f"unknown format: {fmt} (use json|burp|markdown)")
