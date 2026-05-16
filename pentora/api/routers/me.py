from fastapi import APIRouter, Depends
from .. import models, schemas
from ..deps import current_user

router = APIRouter(prefix="/me", tags=["me"])


@router.get("", response_model=schemas.UserMe)
def me(user: models.User = Depends(current_user)):
    return schemas.UserMe(
        id=user.id,
        email=user.email,
        name=user.name,
        orgs=[m.org for m in user.orgs],
    )
