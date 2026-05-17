import secrets
from urllib.parse import urlparse

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..db import get_db
from ..deps import current_org
from ..services.domain_verify import verify

router = APIRouter(prefix="/targets", tags=["targets"])


PLAN_LIMITS = {"free": 1, "starter": 3, "pro": 10, "team": 50}


@router.get("", response_model=list[schemas.TargetOut])
def list_targets(org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    return db.query(models.Target).filter_by(org_id=org.id).order_by(models.Target.id.desc()).all()


@router.post("", response_model=schemas.TargetOut)
def create_target(body: schemas.TargetIn, org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    if not body.url.startswith(("http://", "https://")):
        body.url = "https://" + body.url
    if not urlparse(body.url).netloc:
        raise HTTPException(400, "invalid url")

    count = db.query(models.Target).filter_by(org_id=org.id).count()
    limit = PLAN_LIMITS.get(org.plan, 1)
    if count >= limit:
        raise HTTPException(403, f"target limit reached for plan '{org.plan}' ({limit}). Upgrade to add more.")

    t = models.Target(
        org_id=org.id,
        url=body.url,
        label=body.label or urlparse(body.url).hostname or body.url,
        verification_token=secrets.token_hex(16),
    )
    db.add(t)
    db.commit()
    db.refresh(t)
    return t


@router.get("/{target_id}", response_model=schemas.TargetOut)
def get_target(target_id: int, org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    t = db.get(models.Target, target_id)
    if not t or t.org_id != org.id:
        raise HTTPException(404)
    return t


@router.post("/{target_id}/verify", response_model=schemas.TargetOut)
async def verify_target(target_id: int, org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    t = db.get(models.Target, target_id)
    if not t or t.org_id != org.id:
        raise HTTPException(404)
    ok, method = await verify(t.url, t.verification_token)
    if not ok:
        raise HTTPException(400, f"verification failed: {method}")
    t.verified = True
    db.commit()
    db.refresh(t)
    return t


@router.put("/{target_id}/schedule")
def set_schedule(target_id: int, schedule: str,
                 org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    if schedule not in ("off", "daily", "weekly"):
        raise HTTPException(400, "schedule must be off|daily|weekly")
    if schedule != "off" and org.plan == "free":
        raise HTTPException(403, "scheduled scans require a paid plan")
    t = db.get(models.Target, target_id)
    if not t or t.org_id != org.id:
        raise HTTPException(404)
    t.schedule = schedule
    db.commit()
    db.refresh(t)
    return t


@router.delete("/{target_id}")
def delete_target(target_id: int, org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    t = db.get(models.Target, target_id)
    if not t or t.org_id != org.id:
        raise HTTPException(404)
    db.delete(t)
    db.commit()
    return {"ok": True}
