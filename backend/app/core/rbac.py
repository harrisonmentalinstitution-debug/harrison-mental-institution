"""Role-Based Access Control definitions.

Defines the canonical set of roles and permissions and the default mapping
between them. Permissions are fine-grained strings of the form
``<resource>:<action>``. The mapping here seeds the database and is also used
as a fallback for authorization checks.
"""
from __future__ import annotations

from enum import Enum


class Role(str, Enum):
    PATIENT = "patient"
    THERAPIST = "therapist"
    PSYCHIATRIST = "psychiatrist"
    PSYCHOLOGIST = "psychologist"
    RECEPTIONIST = "receptionist"
    ADMINISTRATOR = "administrator"
    SUPER_ADMINISTRATOR = "super_administrator"


# Clinician roles that may act as assessment reviewers / see patient clinical data
CLINICIAN_ROLES = {Role.THERAPIST, Role.PSYCHIATRIST, Role.PSYCHOLOGIST}
STAFF_ROLES = CLINICIAN_ROLES | {
    Role.RECEPTIONIST,
    Role.ADMINISTRATOR,
    Role.SUPER_ADMINISTRATOR,
}
ADMIN_ROLES = {Role.ADMINISTRATOR, Role.SUPER_ADMINISTRATOR}
REVIEWER_ROLES = CLINICIAN_ROLES | ADMIN_ROLES


class Permission(str, Enum):
    # Users & roles
    USER_READ = "user:read"
    USER_MANAGE = "user:manage"
    ROLE_MANAGE = "role:manage"

    # Assessments
    ASSESSMENT_TAKE = "assessment:take"
    ASSESSMENT_READ_OWN = "assessment:read_own"
    ASSESSMENT_REVIEW = "assessment:review"
    ASSESSMENT_MANAGE = "assessment:manage"

    # Appointments
    APPOINTMENT_BOOK = "appointment:book"
    APPOINTMENT_READ_OWN = "appointment:read_own"
    APPOINTMENT_MANAGE = "appointment:manage"

    # Clinical records
    CLINICAL_READ = "clinical:read"
    CLINICAL_WRITE = "clinical:write"

    # Messaging
    MESSAGE_SEND = "message:send"

    # Blog / CMS
    BLOG_READ = "blog:read"
    BLOG_MANAGE = "blog:manage"
    CMS_MANAGE = "cms:manage"

    # Payments
    PAYMENT_MAKE = "payment:make"
    PAYMENT_MANAGE = "payment:manage"

    # AI
    AI_SUPPORT_USE = "ai:support"
    AI_ADMIN_USE = "ai:admin"

    # Analytics & reports
    ANALYTICS_VIEW = "analytics:view"
    REPORT_GENERATE = "report:generate"

    # Notifications
    NOTIFICATION_READ = "notification:read"

    # Audit / settings
    AUDIT_READ = "audit:read"
    SETTINGS_MANAGE = "settings:manage"


_PATIENT_PERMS = {
    Permission.ASSESSMENT_TAKE,
    Permission.ASSESSMENT_READ_OWN,
    Permission.APPOINTMENT_BOOK,
    Permission.APPOINTMENT_READ_OWN,
    Permission.MESSAGE_SEND,
    Permission.BLOG_READ,
    Permission.PAYMENT_MAKE,
    Permission.AI_SUPPORT_USE,
    Permission.NOTIFICATION_READ,
}

_CLINICIAN_PERMS = _PATIENT_PERMS | {
    Permission.USER_READ,
    Permission.ASSESSMENT_REVIEW,
    Permission.APPOINTMENT_MANAGE,
    Permission.CLINICAL_READ,
    Permission.CLINICAL_WRITE,
    Permission.REPORT_GENERATE,
    Permission.ANALYTICS_VIEW,
}

_RECEPTIONIST_PERMS = {
    Permission.USER_READ,
    Permission.APPOINTMENT_BOOK,
    Permission.APPOINTMENT_MANAGE,
    Permission.MESSAGE_SEND,
    Permission.BLOG_READ,
    Permission.PAYMENT_MAKE,
    Permission.AI_SUPPORT_USE,
    Permission.NOTIFICATION_READ,
}

_ADMIN_PERMS = set(Permission)  # administrators get everything except super-only guards handled in code

ROLE_PERMISSIONS: dict[Role, set[Permission]] = {
    Role.PATIENT: _PATIENT_PERMS,
    Role.THERAPIST: _CLINICIAN_PERMS,
    Role.PSYCHIATRIST: _CLINICIAN_PERMS | {Permission.PAYMENT_MANAGE},
    Role.PSYCHOLOGIST: _CLINICIAN_PERMS,
    Role.RECEPTIONIST: _RECEPTIONIST_PERMS,
    Role.ADMINISTRATOR: _ADMIN_PERMS,
    Role.SUPER_ADMINISTRATOR: _ADMIN_PERMS,
}

ROLE_DESCRIPTIONS: dict[Role, str] = {
    Role.PATIENT: "Individuals accessing screening, appointments and their own records.",
    Role.THERAPIST: "Licensed therapist managing patients, sessions and reviews.",
    Role.PSYCHIATRIST: "Medical doctor managing diagnosis-adjacent care and medication.",
    Role.PSYCHOLOGIST: "Clinical psychologist providing assessment and therapy.",
    Role.RECEPTIONIST: "Front-desk staff handling scheduling and intake.",
    Role.ADMINISTRATOR: "Operational administrator with full platform management.",
    Role.SUPER_ADMINISTRATOR: "Root administrator with unrestricted access.",
}


def permissions_for(role: Role) -> set[str]:
    return {p.value for p in ROLE_PERMISSIONS.get(role, set())}
