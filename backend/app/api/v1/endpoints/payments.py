"""Payment endpoints: packages, checkout, webhooks, refunds, invoices."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user, require_permissions
from app.core.rbac import Permission
from app.models.payment import Invoice, Payment, TherapyPackage
from app.models.user import User
from app.schemas.common import Message
from app.schemas.payment import (
    CheckoutRequest,
    CheckoutResponse,
    InvoiceOut,
    PackageOut,
    PaymentOut,
    RefundRequest,
)
from app.services import payment_service

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.get("/packages", response_model=list[PackageOut])
def list_packages(db: Session = Depends(get_db)):
    return db.execute(
        select(TherapyPackage).where(TherapyPackage.is_active.is_(True))
    ).scalars().all()


@router.post("/checkout", response_model=CheckoutResponse)
def checkout(
    payload: CheckoutRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    result = payment_service.create_checkout(
        db,
        user,
        provider=payload.provider,
        amount=payload.amount,
        appointment_id=payload.appointment_id,
        package_id=payload.package_id,
        is_insurance=payload.is_insurance,
        insurance_provider=payload.insurance_provider,
        insurance_policy_number=payload.insurance_policy_number,
        description=payload.description,
    )
    return CheckoutResponse(**result)


@router.get("", response_model=list[PaymentOut])
def my_payments(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.execute(
        select(Payment).where(Payment.user_id == user.id).order_by(Payment.created_at.desc())
    ).scalars().all()


@router.get("/invoices", response_model=list[InvoiceOut])
def my_invoices(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.execute(
        select(Invoice).where(Invoice.user_id == user.id).order_by(Invoice.issued_at.desc())
    ).scalars().all()


@router.post("/confirm/{reference}", response_model=PaymentOut)
def confirm_sandbox(reference: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Confirm a sandbox/insurance payment (used when no live provider webhook exists)."""
    return payment_service.mark_succeeded(db, reference)


@router.post("/webhook/stripe", response_model=Message)
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    from app.core.config import settings

    payload = await request.body()
    sig = request.headers.get("stripe-signature", "")
    reference = None
    if settings.STRIPE_WEBHOOK_SECRET:
        import stripe

        try:
            event = stripe.Webhook.construct_event(payload, sig, settings.STRIPE_WEBHOOK_SECRET)
        except Exception:  # noqa: BLE001
            return Message(message="invalid signature")
        if event["type"] == "payment_intent.succeeded":
            reference = event["data"]["object"]["id"]
    else:
        import json

        try:
            body = json.loads(payload)
            reference = body.get("data", {}).get("object", {}).get("id")
        except Exception:  # noqa: BLE001
            reference = None
    if reference:
        payment_service.mark_succeeded(db, reference)
    return Message(message="ok")


@router.post("/webhook/paystack", response_model=Message)
async def paystack_webhook(request: Request, db: Session = Depends(get_db)):
    import json

    body = json.loads(await request.body() or b"{}")
    if body.get("event") == "charge.success":
        ref = body.get("data", {}).get("reference")
        if ref:
            payment_service.mark_succeeded(db, ref)
    return Message(message="ok")


@router.post("/{payment_id}/refund", response_model=PaymentOut)
def refund(
    payment_id: int,
    payload: RefundRequest,
    db: Session = Depends(get_db),
    _: User = Depends(require_permissions(Permission.PAYMENT_MANAGE)),
):
    return payment_service.refund(db, payment_id, payload.amount, payload.reason)
