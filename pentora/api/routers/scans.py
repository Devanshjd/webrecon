from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..db import get_db
from ..deps import current_org
from ..services import scan_runner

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
def create_scan(body: schemas.ScanIn, org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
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
    scan_runner.kick_off(s.id)
    return s


@router.get("/{scan_id}", response_model=schemas.ScanDetail)
def get_scan(scan_id: int, org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    s = db.get(models.Scan, scan_id)
    if not s or s.target.org_id != org.id:
        raise HTTPException(404)
    return s
