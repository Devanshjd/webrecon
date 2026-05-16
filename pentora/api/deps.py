"""Auth dependency: extracts current user from Clerk JWT (or dev header in dev mode)."""
import json
from typing import Optional

import httpx
from fastapi import Depends, Header, HTTPException, status
from jose import jwt, jwk
from sqlalchemy.orm import Session

from .config import settings
from .db import get_db
from . import models


_JWKS_CACHE: dict[str, dict] = {}


async def _get_jwks() -> dict:
    if not settings.clerk_jwt_issuer:
        return {}
    if "jwks" in _JWKS_CACHE:
        return _JWKS_CACHE["jwks"]
    url = settings.clerk_jwt_issuer.rstrip("/") + "/.well-known/jwks.json"
    async with httpx.AsyncClient(timeout=10) as c:
        r = await c.get(url)
        _JWKS_CACHE["jwks"] = r.json()
    return _JWKS_CACHE["jwks"]


async def _verify_clerk_jwt(token: str) -> dict:
    jwks = await _get_jwks()
    headers = jwt.get_unverified_header(token)
    kid = headers.get("kid")
    key = next((k for k in jwks.get("keys", []) if k.get("kid") == kid), None)
    if not key:
        raise HTTPException(401, "unknown JWT key")
    public_key = jwk.construct(key)
    try:
        claims = jwt.decode(
            token,
            json.dumps(key),
            algorithms=[key.get("alg", "RS256")],
            options={"verify_aud": bool(settings.clerk_jwt_audience)},
            audience=settings.clerk_jwt_audience or None,
            issuer=settings.clerk_jwt_issuer,
        )
        return claims
    except Exception as e:
        raise HTTPException(401, f"jwt verify failed: {e}")


async def current_user(
    authorization: Optional[str] = Header(None),
    x_dev_user: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> models.User:
    """Return the User row for the current caller, creating it if first seen."""
    # DEV MODE: trust X-Dev-User header (email or id)
    if settings.dev_mode and x_dev_user:
        email = x_dev_user.lower()
        uid = f"dev_{email}"
        user = db.get(models.User, uid)
        if not user:
            user = models.User(id=uid, email=email, name=email.split("@")[0])
            db.add(user)
            # auto-create personal org
            org = models.Org(name=f"{user.name}'s org", slug=f"{user.name}-{uid[-6:]}", plan="free")
            db.add(org)
            db.flush()
            db.add(models.Membership(user_id=uid, org_id=org.id, role="owner"))
            db.commit()
            db.refresh(user)
        return user

    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "missing bearer token")
    token = authorization.split(" ", 1)[1]
    claims = await _verify_clerk_jwt(token)
    uid = claims.get("sub")
    email = claims.get("email") or claims.get("primary_email_address") or ""
    name = claims.get("name") or claims.get("first_name") or email.split("@")[0]
    if not uid:
        raise HTTPException(401, "no subject in token")
    user = db.get(models.User, uid)
    if not user:
        user = models.User(id=uid, email=email, name=name)
        db.add(user)
        org = models.Org(name=f"{name}'s org", slug=f"{name.lower()}-{uid[-6:]}", plan="free")
        db.add(org)
        db.flush()
        db.add(models.Membership(user_id=uid, org_id=org.id, role="owner"))
        db.commit()
        db.refresh(user)
    return user


def current_org(user: models.User = Depends(current_user), db: Session = Depends(get_db)) -> models.Org:
    """Pick the user's first org (TODO: support org switcher via header)."""
    if not user.orgs:
        raise HTTPException(403, "no org for user")
    return user.orgs[0].org
