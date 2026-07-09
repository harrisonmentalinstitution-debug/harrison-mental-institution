"""Payment schemas."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import PaymentProvider, PaymentStatus
from app.schemas.common import ORMModel


class PackageOut(ORMModel):
    id: int
    slug: str
    name: str
    description: str
    session_count: int
    price: float
    currency: str
    is_active: bool
    features: list = []


class PackageIn(BaseModel):
    name: str
    description: str = ""
    session_count: int = 1
    price: float = 100.0
    currency: str = "USD"
    features: list[str] = []
    is_active: bool = True


class CheckoutRequest(BaseModel):
    provider: PaymentProvider = PaymentProvider.STRIPE
    amount: float | None = None
    appointment_id: int | None = None
    package_id: int | None = None
    is_insurance: bool = False
    insurance_provider: str | None = None
    insurance_policy_number: str | None = None
    description: str = ""


class CheckoutResponse(BaseModel):
    payment_id: int
    provider: PaymentProvider
    checkout_url: str | None = None
    client_secret: str | None = None
    reference: str
    publishable_key: str | None = None


class PaymentOut(ORMModel):
    id: int
    provider: PaymentProvider
    provider_reference: str | None
    status: PaymentStatus
    amount: float
    currency: str
    description: str
    is_insurance: bool
    refunded_amount: float
    paid_at: datetime | None
    created_at: datetime


class RefundRequest(BaseModel):
    amount: float | None = Field(None, description="Partial amount; full refund if omitted.")
    reason: str = ""


class InvoiceOut(ORMModel):
    id: int
    number: str
    subtotal: float
    tax: float
    total: float
    currency: str
    line_items: list = []
    issued_at: datetime
