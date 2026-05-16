import hashlib
import secrets

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from .. import models, schemas
from ..db import get_db
from ..deps import current_org

router = APIRouter(prefix="/api-keys", tags=["api-keys"])


def _new_key():
    raw = "pntr_" + secrets.token_urlsafe(28)
    prefix = raw[:12]
    h = hashlib.sha256(raw.encode()).hexdigest()
    return raw, prefix, h


@router.get("", response_model=list[schemas.ApiKeyOut])
def list_keys(org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    return db.query(models.ApiKey).filter_by(org_id=org.id).order_by(models.ApiKey.id.desc()).all()


@router.post("", response_model=schemas.ApiKeyCreated)
def create_key(name: str, org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    raw, prefix, h = _new_key()
    k = models.ApiKey(org_id=org.id, name=name, key_prefix=prefix, key_hash=h)
    db.add(k)
    db.commit()
    db.refresh(k)
    return schemas.ApiKeyCreated(
        id=k.id, name=k.name, key_prefix=k.key_prefix, created_at=k.created_at,
        last_used_at=k.last_used_at, key=raw,
    )


@router.delete("/{key_id}")
def delete_key(key_id: int, org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    k = db.get(models.ApiKey, key_id)
    if not k or k.org_id != org.id:
        raise HTTPException(404)
    db.delete(k)
    db.commit()
    return {"ok": True}
