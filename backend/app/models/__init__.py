"""ORM models package — import all models so metadata is fully populated."""
from app.core.database import Base  # noqa: F401
from app.models.appointment import (  # noqa: F401
    Appointment,
    AvailabilitySlot,
    TherapistProfile,
)
from app.models.assessment import (  # noqa: F401
    AssessmentQuestion,
    AssessmentReview,
    AssessmentSubmission,
    AssessmentTemplate,
)
from app.models.clinical import (  # noqa: F401
    DocumentUpload,
    JournalEntry,
    MedicationReminder,
    MoodEntry,
    SessionNote,
    TreatmentPlan,
)
from app.models.content import (  # noqa: F401
    FAQ,
    BlogCategory,
    BlogPost,
    CareerPosting,
    ContactRequest,
    JobApplication,
    Resource,
    Service,
    Testimonial,
)
from app.models.messaging import (  # noqa: F401
    Conversation,
    Message,
    MessageAttachment,
    MessageReceipt,
)
from app.models.payment import Invoice, Payment, TherapyPackage  # noqa: F401
from app.models.system import (  # noqa: F401
    AIConversation,
    AIMessage,
    AuditLog,
    EmailTemplate,
    Notification,
    SiteSetting,
)
from app.models.user import (  # noqa: F401
    BackupCode,
    EmailToken,
    LoginHistory,
    Permission,
    RefreshToken,
    RoleModel,
    User,
    UserDevice,
)

__all__ = [
    "Base",
    "User",
    "RoleModel",
    "Permission",
    "RefreshToken",
    "BackupCode",
    "UserDevice",
    "LoginHistory",
    "EmailToken",
    "AssessmentTemplate",
    "AssessmentQuestion",
    "AssessmentSubmission",
    "AssessmentReview",
    "TherapistProfile",
    "AvailabilitySlot",
    "Appointment",
    "Conversation",
    "Message",
    "MessageAttachment",
    "MessageReceipt",
    "SessionNote",
    "TreatmentPlan",
    "MoodEntry",
    "JournalEntry",
    "MedicationReminder",
    "DocumentUpload",
    "Service",
    "BlogCategory",
    "BlogPost",
    "Resource",
    "FAQ",
    "Testimonial",
    "CareerPosting",
    "JobApplication",
    "ContactRequest",
    "TherapyPackage",
    "Payment",
    "Invoice",
    "Notification",
    "AuditLog",
    "AIConversation",
    "AIMessage",
    "SiteSetting",
    "EmailTemplate",
]
