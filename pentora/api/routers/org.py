from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .. import models
from ..db import get_db
from ..deps import current_org, current_user

router = APIRouter(prefix="/org", tags=["org"])


class MemberOut(BaseModel):
    user_id: str
    email: str
    name: str
    role: str


class InviteIn(BaseModel):
    email: str
    role: str = "member"


class NotifIn(BaseModel):
    slack_webhook_url: str | None = None
    notify_email_on_scan_done: bool | None = None
    notify_email_on_high_finding: bool | None = None


@router.get("/members", response_model=list[MemberOut])
def list_members(org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    rows = []
    for m in org.members:
        rows.append(MemberOut(user_id=m.user.id, email=m.user.email, name=m.user.name, role=m.role))
    return rows


@router.post("/invite", response_model=MemberOut)
def invite(body: InviteIn, user: models.User = Depends(current_user),
           org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    # check current user is owner/admin
    me_m = next((m for m in org.members if m.user_id == user.id), None)
    if not me_m or me_m.role not in ("owner", "admin"):
        raise HTTPException(403, "only owner/admin can invite")

    email = body.email.lower().strip()
    if not email:
        raise HTTPException(400, "email required")

    # find or create user (in dev: stub; in prod: send invite email via Clerk)
    invited = db.query(models.User).filter_by(email=email).first()
    if not invited:
        uid = f"dev_{email}"
        invited = models.User(id=uid, email=email, name=email.split("@")[0])
        db.add(invited)
        db.flush()

    existing = next((m for m in org.members if m.user_id == invited.id), None)
    if existing:
        raise HTTPException(400, "user already a member")

    db.add(models.Membership(user_id=invited.id, org_id=org.id, role=body.role))
    db.commit()
    return MemberOut(user_id=invited.id, email=invited.email, name=invited.name, role=body.role)


@router.delete("/members/{user_id}")
def remove_member(user_id: str, user: models.User = Depends(current_user),
                  org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    me_m = next((m for m in org.members if m.user_id == user.id), None)
    if not me_m or me_m.role not in ("owner", "admin"):
        raise HTTPException(403, "only owner/admin")
    if user_id == user.id:
        raise HTTPException(400, "can't remove yourself; transfer ownership first")
    target = next((m for m in org.members if m.user_id == user_id), None)
    if not target:
        raise HTTPException(404)
    db.delete(target)
    db.commit()
    return {"ok": True}


@router.get("/notifications")
def get_notifs(org: models.Org = Depends(current_org)):
    return {
        "slack_webhook_url": org.slack_webhook_url,
        "notify_email_on_scan_done": org.notify_email_on_scan_done,
        "notify_email_on_high_finding": org.notify_email_on_high_finding,
    }


@router.put("/notifications")
def set_notifs(body: NotifIn, org: models.Org = Depends(current_org), db: Session = Depends(get_db)):
    if body.slack_webhook_url is not None:
        org.slack_webhook_url = body.slack_webhook_url
    if body.notify_email_on_scan_done is not None:
        org.notify_email_on_scan_done = body.notify_email_on_scan_done
    if body.notify_email_on_high_finding is not None:
        org.notify_email_on_high_finding = body.notify_email_on_high_finding
    db.commit()
    return get_notifs(org)
