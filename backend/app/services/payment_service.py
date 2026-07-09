"""Payment orchestration across Stripe, Paystack and Flutterwave."""
from __future__ import annotations

import secrets
from datetime import UTC, datetime

import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import NotFoundError, ValidationError
from app.core.logging import get_logger
from app.models.appointment import Appointment
from app.models.enums import NotificationType, PaymentProvider, PaymentStatus
from app.models.payment import Invoice, Payment, TherapyPackage
from app.models.user import User
from app.services import notifications as notif_service

logger = get_logger("app.payments")


def _resolve_amount(
    db: Session, amount: float | None, appointment_id: int | None, package_id: int | None
) -> tuple[float, str]:
    if package_id:
        pkg = db.get(TherapyPackage, package_id)
        if not pkg:
            raise NotFoundError("Package not found.")
        return pkg.price, f"Therapy package: {pkg.name}"
    if appointment_id:
        appt = db.get(Appointment, appointment_id)
        if not appt:
            raise NotFoundError("Appointment not found.")
        return appt.price, "Consultation fee"
    if amount and amount > 0:
        return amount, "Payment"
    raise ValidationError("A payable amount could not be determined.")


def create_checkout(
    db: Session,
    user: User,
    *,
    provider: PaymentProvider,
    amount: float | None,
    appointment_id: int | None,
    package_id: int | None,
    is_insurance: bool,
    insurance_provider: str | None,
    insurance_policy_number: str | None,
    description: str,
) -> dict:
    resolved_amount, default_desc = _resolve_amount(db, amount, appointment_id, package_id)
    reference = f"HMI-{secrets.token_hex(8).upper()}"

    payment = Payment(
        user_id=user.id,
        provider=provider if not is_insurance else PaymentProvider.INSURANCE,
        provider_reference=reference,
        status=PaymentStatus.PENDING,
        amount=resolved_amount,
        currency=settings.PAYMENT_CURRENCY,
        description=description or default_desc,
        appointment_id=appointment_id,
        package_id=package_id,
        is_insurance=is_insurance,
        insurance_provider=insurance_provider,
        insurance_policy_number=insurance_policy_number,
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)

    result = {
        "payment_id": payment.id,
        "provider": payment.provider,
        "reference": reference,
        "checkout_url": None,
        "client_secret": None,
        "publishable_key": None,
    }

    if is_insurance:
        # Insurance claims are recorded as pending manual verification.
        return result

    if provider == PaymentProvider.STRIPE:
        result.update(_stripe_intent(payment))
    elif provider == PaymentProvider.PAYSTACK:
        result.update(_paystack_init(payment, user.email))
    elif provider == PaymentProvider.FLUTTERWAVE:
        result.update(_flutterwave_init(payment, user))
    return result


def _stripe_intent(payment: Payment) -> dict:
    if not settings.STRIPE_SECRET_KEY:
        # Deterministic sandbox reference so the flow is testable without keys.
        return {"client_secret": f"pi_test_{payment.provider_reference}_secret", "publishable_key": settings.STRIPE_PUBLISHABLE_KEY}
    import stripe

    stripe.api_key = settings.STRIPE_SECRET_KEY
    intent = stripe.PaymentIntent.create(
        amount=int(payment.amount * 100),
        currency=payment.currency.lower(),
        metadata={"reference": payment.provider_reference, "payment_id": str(payment.id)},
        automatic_payment_methods={"enabled": True},
    )
    payment.provider_reference = intent.id
    return {"client_secret": intent.client_secret, "publishable_key": settings.STRIPE_PUBLISHABLE_KEY}


def _paystack_init(payment: Payment, email: str) -> dict:
    if not settings.PAYSTACK_SECRET_KEY:
        return {"checkout_url": f"{settings.FRONTEND_URL}/payments/sandbox?ref={payment.provider_reference}"}
    resp = httpx.post(
        "https://api.paystack.co/transaction/initialize",
        headers={"Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}"},
        json={
            "email": email,
            "amount": int(payment.amount * 100),
            "reference": payment.provider_reference,
            "currency": payment.currency,
        },
        timeout=20,
    )
    data = resp.json().get("data", {})
    return {"checkout_url": data.get("authorization_url")}


def _flutterwave_init(payment: Payment, user: User) -> dict:
    if not settings.FLUTTERWAVE_SECRET_KEY:
        return {"checkout_url": f"{settings.FRONTEND_URL}/payments/sandbox?ref={payment.provider_reference}"}
    resp = httpx.post(
        "https://api.flutterwave.com/v3/payments",
        headers={"Authorization": f"Bearer {settings.FLUTTERWAVE_SECRET_KEY}"},
        json={
            "tx_ref": payment.provider_reference,
            "amount": payment.amount,
            "currency": payment.currency,
            "redirect_url": f"{settings.FRONTEND_URL}/payments/callback",
            "customer": {"email": user.email, "name": user.full_name},
        },
        timeout=20,
    )
    return {"checkout_url": resp.json().get("data", {}).get("link")}


def mark_succeeded(db: Session, reference: str) -> Payment:
    payment = db.execute(
        select(Payment).where(Payment.provider_reference == reference)
    ).scalar_one_or_none()
    if not payment:
        raise NotFoundError("Payment not found.")
    if payment.status == PaymentStatus.SUCCEEDED:
        return payment

    payment.status = PaymentStatus.SUCCEEDED
    payment.paid_at = datetime.now(UTC)

    if payment.appointment_id:
        appt = db.get(Appointment, payment.appointment_id)
        if appt:
            appt.is_paid = True

    invoice = _create_invoice(db, payment)
    db.commit()

    notif_service.notify(
        db,
        user_id=payment.user_id,
        type=NotificationType.PAYMENT_RECEIPT,
        title="Payment received",
        body=f"We received your payment of {payment.currency} {payment.amount:.2f}. "
        f"Invoice {invoice.number}.",
        link="/dashboard/billing",
        data={"payment_id": payment.id, "invoice": invoice.number},
    )
    db.refresh(payment)
    return payment


def _create_invoice(db: Session, payment: Payment) -> Invoice:
    number = f"INV-{datetime.now(UTC):%Y%m}-{payment.id:06d}"
    invoice = Invoice(
        payment_id=payment.id,
        number=number,
        user_id=payment.user_id,
        subtotal=payment.amount,
        tax=0.0,
        total=payment.amount,
        currency=payment.currency,
        line_items=[{"description": payment.description, "amount": payment.amount}],
        issued_at=datetime.now(UTC),
    )
    db.add(invoice)
    db.flush()
    return invoice


def refund(db: Session, payment_id: int, amount: float | None, reason: str) -> Payment:
    payment = db.get(Payment, payment_id)
    if not payment:
        raise NotFoundError("Payment not found.")
    if payment.status not in (PaymentStatus.SUCCEEDED, PaymentStatus.PARTIALLY_REFUNDED):
        raise ValidationError("Only successful payments can be refunded.")

    refund_amount = amount if amount is not None else payment.amount - payment.refunded_amount
    if refund_amount <= 0 or refund_amount > (payment.amount - payment.refunded_amount):
        raise ValidationError("Invalid refund amount.")

    if payment.provider == PaymentProvider.STRIPE and settings.STRIPE_SECRET_KEY:
        import stripe

        stripe.api_key = settings.STRIPE_SECRET_KEY
        try:
            stripe.Refund.create(
                payment_intent=payment.provider_reference,
                amount=int(refund_amount * 100),
            )
        except Exception as exc:  # noqa: BLE001
            logger.error("Stripe refund failed: %s", exc)
            raise ValidationError("Refund could not be processed with the provider.") from exc

    payment.refunded_amount += refund_amount
    payment.status = (
        PaymentStatus.REFUNDED
        if payment.refunded_amount >= payment.amount
        else PaymentStatus.PARTIALLY_REFUNDED
    )
    payment.metadata_json = {**payment.metadata_json, "refund_reason": reason}
    db.commit()
    db.refresh(payment)
    return payment
