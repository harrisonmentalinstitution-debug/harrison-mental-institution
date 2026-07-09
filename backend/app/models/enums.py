"""Shared enumerations used across ORM models and schemas."""
from __future__ import annotations

import enum


class AssessmentStatus(str, enum.Enum):
    IN_PROGRESS = "in_progress"      # user is still answering / auto-saved
    SUBMITTED = "submitted"          # awaiting reviewer pickup
    UNDER_REVIEW = "under_review"    # a reviewer has claimed it
    INFO_REQUESTED = "info_requested"  # reviewer asked for more information
    APPROVED = "approved"            # released to patient
    REJECTED = "rejected"            # not released


class ReviewDecision(str, enum.Enum):
    APPROVE = "approve"
    REJECT = "reject"
    REQUEST_INFO = "request_info"
    COMMENT = "comment"
    RECOMMEND_APPOINTMENT = "recommend_appointment"


class SeverityBand(str, enum.Enum):
    MINIMAL = "minimal"
    MILD = "mild"
    MODERATE = "moderate"
    MODERATELY_SEVERE = "moderately_severe"
    SEVERE = "severe"


class AppointmentType(str, enum.Enum):
    IN_PERSON = "in_person"
    ONLINE = "online"
    HOME_VISIT = "home_visit"


class AppointmentStatus(str, enum.Enum):
    REQUESTED = "requested"
    CONFIRMED = "confirmed"
    RESCHEDULED = "rescheduled"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    WAITLISTED = "waitlisted"


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    REFUNDED = "refunded"
    PARTIALLY_REFUNDED = "partially_refunded"


class PaymentProvider(str, enum.Enum):
    STRIPE = "stripe"
    PAYSTACK = "paystack"
    FLUTTERWAVE = "flutterwave"
    INSURANCE = "insurance"


class NotificationChannel(str, enum.Enum):
    IN_APP = "in_app"
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


class NotificationType(str, enum.Enum):
    ASSESSMENT_SUBMITTED = "assessment_submitted"
    ASSESSMENT_APPROVED = "assessment_approved"
    ASSESSMENT_REJECTED = "assessment_rejected"
    ASSESSMENT_INFO_REQUESTED = "assessment_info_requested"
    APPOINTMENT_BOOKED = "appointment_booked"
    APPOINTMENT_REMINDER = "appointment_reminder"
    APPOINTMENT_CANCELLED = "appointment_cancelled"
    MESSAGE_RECEIVED = "message_received"
    PAYMENT_RECEIPT = "payment_receipt"
    SYSTEM = "system"


class BlogStatus(str, enum.Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    ARCHIVED = "archived"


class ResourceType(str, enum.Enum):
    ARTICLE = "article"
    VIDEO = "video"
    INFOGRAPHIC = "infographic"
    GUIDE = "guide"
    PODCAST = "podcast"
    RESEARCH = "research"


class ContactStatus(str, enum.Enum):
    NEW = "new"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    SPAM = "spam"


class AIAssistantType(str, enum.Enum):
    SUPPORT = "support"
    ADMIN = "admin"


class MoodLevel(int, enum.Enum):
    VERY_LOW = 1
    LOW = 2
    NEUTRAL = 3
    GOOD = 4
    VERY_GOOD = 5
