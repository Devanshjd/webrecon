from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from .. import models, schemas
from ..config import settings
from ..db import get_db
from ..deps import current_org, current_user

router = APIRouter(prefix="/billing", tags=["billing"])


def _stripe():
    if not settings.stripe_secret_key:
        raise HTTPException(503, "Stripe not configured. Set STRIPE_SECRET_KEY in the API .env.")
    import stripe
    stripe.api_key = settings.stripe_secret_key
    return stripe


PRICE_BY_PLAN = lambda: {
    "starter": settings.stripe_price_starter,
    "pro":     settings.stripe_price_pro,
    "team":    settings.stripe_price_team,
}


@router.post("/checkout")
def create_checkout(body: schemas.CheckoutSession,
                    org: models.Org = Depends(current_org),
                    user: models.User = Depends(current_user),
                    db: Session = Depends(get_db)):
    stripe = _stripe()
    price_id = PRICE_BY_PLAN().get(body.plan)
    if not price_id:
        raise HTTPException(400, f"unknown or unconfigured plan: {body.plan}")
    if not org.stripe_customer_id:
        cust = stripe.Customer.create(email=user.email, name=org.name, metadata={"org_id": org.id})
        org.stripe_customer_id = cust.id
        db.commit()
    sess = stripe.checkout.Session.create(
        mode="subscription",
        customer=org.stripe_customer_id,
        line_items=[{"price": price_id, "quantity": 1}],
        success_url=f"{settings.frontend_url}/settings/billing?success=1",
        cancel_url=f"{settings.frontend_url}/settings/billing?canceled=1",
        metadata={"org_id": org.id, "plan": body.plan},
    )
    return {"url": sess.url}


@router.post("/portal")
def customer_portal(org: models.Org = Depends(current_org)):
    stripe = _stripe()
    if not org.stripe_customer_id:
        raise HTTPException(400, "no Stripe customer yet — start a checkout first")
    sess = stripe.billing_portal.Session.create(
        customer=org.stripe_customer_id,
        return_url=f"{settings.frontend_url}/settings/billing",
    )
    return {"url": sess.url}


@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    stripe = _stripe()
    payload = await request.body()
    sig = request.headers.get("stripe-signature", "")
    try:
        event = stripe.Webhook.construct_event(payload, sig, settings.stripe_webhook_secret)
    except Exception as e:
        raise HTTPException(400, f"bad signature: {e}")

    t = event["type"]
    obj = event["data"]["object"]
    if t == "checkout.session.completed":
        org_id = int(obj["metadata"].get("org_id", 0))
        plan = obj["metadata"].get("plan", "")
        sub_id = obj.get("subscription")
        org = db.get(models.Org, org_id) if org_id else None
        if org:
            org.plan = plan
            org.stripe_subscription_id = sub_id or ""
            db.commit()
    elif t in ("customer.subscription.deleted", "customer.subscription.canceled"):
        cust_id = obj.get("customer")
        org = db.query(models.Org).filter_by(stripe_customer_id=cust_id).first()
        if org:
            org.plan = "free"
            org.stripe_subscription_id = ""
            db.commit()
    return {"ok": True}
