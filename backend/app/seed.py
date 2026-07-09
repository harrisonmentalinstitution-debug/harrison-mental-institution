"""Idempotent database seeding: roles, users, assessments, catalogue content.

Run with: python -m app.seed
"""
from __future__ import annotations

from datetime import UTC, datetime, time

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import SessionLocal, engine
from app.core.logging import configure_logging, get_logger
from app.core.rbac import ROLE_DESCRIPTIONS, Role, permissions_for
from app.core.security import hash_password
from app.data.assessments import ASSESSMENTS, DEFAULT_BANDS
from app.data.catalog import (
    BLOG_CATEGORIES,
    BLOG_POSTS,
    CAREERS,
    FAQS,
    PACKAGES,
    RESOURCES,
    SERVICES,
    TESTIMONIALS,
)
from app.models import Base
from app.models.appointment import AvailabilitySlot, TherapistProfile
from app.models.assessment import AssessmentQuestion, AssessmentTemplate
from app.models.content import (
    FAQ,
    BlogCategory,
    BlogPost,
    CareerPosting,
    Resource,
    Service,
    Testimonial,
)
from app.models.enums import BlogStatus, ResourceType
from app.models.payment import TherapyPackage
from app.models.system import EmailTemplate, SiteSetting
from app.models.user import Permission, RoleModel, User

configure_logging()
logger = get_logger("app.seed")

DEMO_PASSWORD_ADMIN = "Passw0rd!Admin"
DEMO_PASSWORD_USER = "Passw0rd!User"


def seed_roles(db: Session) -> dict[str, RoleModel]:
    # ensure permissions exist
    all_codes: set[str] = set()
    for role in Role:
        all_codes |= permissions_for(role)
    for code in all_codes:
        if not db.execute(select(Permission).where(Permission.code == code)).scalar_one_or_none():
            db.add(Permission(code=code, description=code.replace(":", " ").title()))
    db.flush()

    roles: dict[str, RoleModel] = {}
    for role in Role:
        obj = db.execute(select(RoleModel).where(RoleModel.name == role.value)).scalar_one_or_none()
        if not obj:
            obj = RoleModel(name=role.value, description=ROLE_DESCRIPTIONS[role])
            db.add(obj)
            db.flush()
        # sync permissions
        desired = permissions_for(role)
        obj.permissions = db.execute(
            select(Permission).where(Permission.code.in_(desired))
        ).scalars().all()
        roles[role.value] = obj
    db.commit()
    logger.info("Seeded %s roles.", len(roles))
    return roles


def _upsert_user(
    db: Session,
    roles: dict[str, RoleModel],
    *,
    email: str,
    first: str,
    last: str,
    password: str,
    role_names: list[str],
    verified: bool = True,
) -> User:
    user = db.execute(select(User).where(User.email == email)).scalar_one_or_none()
    if not user:
        user = User(
            email=email,
            hashed_password=hash_password(password),
            first_name=first,
            last_name=last,
            is_email_verified=verified,
            accepted_terms_at=datetime.now(UTC),
        )
        db.add(user)
        db.flush()
    user.roles = [roles[r] for r in role_names]
    db.commit()
    return user


def seed_users(db: Session, roles: dict[str, RoleModel]) -> None:
    _upsert_user(db, roles, email="superadmin@harrison.health", first="Super", last="Admin",
                 password=DEMO_PASSWORD_ADMIN, role_names=["super_administrator", "administrator"])
    _upsert_user(db, roles, email="admin@harrison.health", first="Alex", last="Morgan",
                 password=DEMO_PASSWORD_ADMIN, role_names=["administrator"])
    _upsert_user(db, roles, email="receptionist@harrison.health", first="Riley", last="Chen",
                 password=DEMO_PASSWORD_USER, role_names=["receptionist"])
    _upsert_user(db, roles, email="patient@harrison.health", first="Jordan", last="Blake",
                 password=DEMO_PASSWORD_USER, role_names=["patient"])

    clinicians = [
        ("therapist@harrison.health", "Dr. Lena", "Park", "therapist",
         "Clinical Psychologist", ["anxiety", "depression", "stress-management"]),
        ("psychiatrist@harrison.health", "Dr. Samuel", "Reed", "psychiatrist",
         "Consultant Psychiatrist", ["bipolar-disorder", "medication-management", "schizophrenia"]),
        ("psychologist@harrison.health", "Dr. Maria", "Santos", "psychologist",
         "Clinical Psychologist", ["ptsd", "trauma", "grief"]),
    ]
    for email, first, last, role, title, specialties in clinicians:
        user = _upsert_user(db, roles, email=email, first=first, last=last,
                            password=DEMO_PASSWORD_USER, role_names=[role])
        profile = db.execute(
            select(TherapistProfile).where(TherapistProfile.user_id == user.id)
        ).scalar_one_or_none()
        if not profile:
            profile = TherapistProfile(user_id=user.id)
            db.add(profile)
            db.flush()
        profile.title = title
        profile.specialties = specialties
        profile.languages = ["English"]
        profile.years_experience = 8
        profile.accepting_new_patients = True
        profile.session_fee = 120.0
        profile.headline = f"{title} supporting your journey to wellbeing"
        profile.about = (
            f"{first} {last} is a compassionate {title.lower()} with experience across "
            f"{', '.join(specialties)}."
        )
        # weekly availability Mon-Fri 09:00-17:00
        if not profile.availability:
            for weekday in range(0, 5):
                db.add(AvailabilitySlot(
                    therapist_id=profile.id, weekday=weekday,
                    start_time=time(9, 0), end_time=time(17, 0), slot_minutes=60,
                ))
        db.commit()
    logger.info("Seeded demo users and clinicians.")


def seed_assessments(db: Session) -> None:
    for spec in ASSESSMENTS:
        tpl = db.execute(
            select(AssessmentTemplate).where(AssessmentTemplate.slug == spec["slug"])
        ).scalar_one_or_none()
        if not tpl:
            tpl = AssessmentTemplate(slug=spec["slug"], title=spec["title"])
            db.add(tpl)
        tpl.title = spec["title"]
        tpl.subtitle = spec["subtitle"]
        tpl.description = spec.get("description", spec["subtitle"])
        tpl.category = spec["category"]
        tpl.estimated_minutes = spec["estimated_minutes"]
        tpl.is_active = True
        tpl.scoring_bands = DEFAULT_BANDS
        tpl.max_score = float(len(spec["questions"]) * 5)
        db.flush()
        # reset questions
        db.query(AssessmentQuestion).filter(AssessmentQuestion.template_id == tpl.id).delete()
        for i, q in enumerate(spec["questions"], start=1):
            db.add(AssessmentQuestion(
                template_id=tpl.id, order=i, text=q["text"],
                dimension=q.get("dimension"), reverse_scored=q.get("reverse", False),
                weight=q.get("weight", 1.0),
            ))
        db.commit()
    logger.info("Seeded %s assessments.", len(ASSESSMENTS))


def seed_content(db: Session) -> None:
    for order, (slug, name, icon, category, desc) in enumerate(SERVICES):
        svc = db.execute(select(Service).where(Service.slug == slug)).scalar_one_or_none()
        if not svc:
            svc = Service(slug=slug, name=name)
            db.add(svc)
        svc.name, svc.icon, svc.category = name, icon, category
        svc.short_description = desc
        svc.description = (
            f"{desc} Our licensed team offers personalized, evidence-based care for {name.lower()}. "
            "Every step respects your pace and privacy.\n\n"
            "Note: mental health screenings on this platform are educational tools and are not a "
            "medical diagnosis."
        )
        svc.base_price = 120.0
        svc.order = order
        svc.approaches = ["Cognitive Behavioural Therapy", "Person-Centred Therapy", "Mindfulness"]
        svc.symptoms = ["Persistent low mood", "Difficulty coping", "Changes in sleep or appetite"]
    db.commit()

    for q, a, cat in FAQS:
        if not db.execute(select(FAQ).where(FAQ.question == q)).scalar_one_or_none():
            db.add(FAQ(question=q, answer=a, category=cat))
    db.commit()

    for slug, title, rtype, summary in RESOURCES:
        if not db.execute(select(Resource).where(Resource.slug == slug)).scalar_one_or_none():
            db.add(Resource(
                slug=slug, title=title, summary=summary,
                body=f"{summary}\n\nThis resource is for educational purposes only.",
                resource_type=ResourceType(rtype),
            ))
    db.commit()

    cats: dict[str, BlogCategory] = {}
    for slug, name in BLOG_CATEGORIES:
        c = db.execute(select(BlogCategory).where(BlogCategory.slug == slug)).scalar_one_or_none()
        if not c:
            c = BlogCategory(slug=slug, name=name)
            db.add(c)
            db.flush()
        cats[slug] = c
    db.commit()

    author = db.execute(select(User).where(User.email == "admin@harrison.health")).scalar_one_or_none()
    for slug, title, cat_slug, excerpt, content in BLOG_POSTS:
        if not db.execute(select(BlogPost).where(BlogPost.slug == slug)).scalar_one_or_none():
            db.add(BlogPost(
                slug=slug, title=title, excerpt=excerpt, content=content,
                category_id=cats[cat_slug].id, author_id=author.id if author else None,
                status=BlogStatus.PUBLISHED, is_featured=(slug == BLOG_POSTS[0][0]),
                published_at=datetime.now(UTC),
                reading_minutes=max(1, len(content.split()) // 200),
                tags=["mental health", "wellbeing"],
            ))
    db.commit()

    for slug, name, count, price, features in PACKAGES:
        if not db.execute(select(TherapyPackage).where(TherapyPackage.slug == slug)).scalar_one_or_none():
            db.add(TherapyPackage(
                slug=slug, name=name, session_count=count, price=price,
                description=f"{name}: {count} sessions of personalized care.",
                features=features,
            ))
    db.commit()

    for author_name, role, quote, rating in TESTIMONIALS:
        if not db.execute(select(Testimonial).where(Testimonial.quote == quote)).scalar_one_or_none():
            db.add(Testimonial(author_name=author_name, author_role=role, quote=quote, rating=rating))
    db.commit()

    for slug, title, dept, loc, etype, desc, reqs in CAREERS:
        if not db.execute(select(CareerPosting).where(CareerPosting.slug == slug)).scalar_one_or_none():
            db.add(CareerPosting(
                slug=slug, title=title, department=dept, location=loc,
                employment_type=etype, description=desc, requirements=reqs,
            ))
    db.commit()
    logger.info("Seeded services, FAQs, resources, blog, packages, testimonials, careers.")


def seed_settings(db: Session) -> None:
    settings_data = [
        ("site.contact", {"email": "care@harrison.health", "phone": "+1 (555) 010-2040",
                          "address": "100 Wellbeing Ave, Suite 200"}, True),
        ("site.hours", {"weekdays": "8:00 AM - 8:00 PM", "saturday": "9:00 AM - 4:00 PM",
                        "sunday": "Closed"}, True),
        ("site.emergency", {"lines": [
            {"label": "Emergency Services", "number": "911"},
            {"label": "988 Suicide & Crisis Lifeline", "number": "988"},
        ]}, True),
        ("ai.support.enabled", {"enabled": True}, True),
    ]
    for key, value, public in settings_data:
        s = db.execute(select(SiteSetting).where(SiteSetting.key == key)).scalar_one_or_none()
        if not s:
            db.add(SiteSetting(key=key, value=value, is_public=public,
                               description=key.replace(".", " ").title()))
    db.commit()

    templates = [
        ("welcome", "Welcome Email", "Welcome to Harrison Mental Institution",
         "<p>Hi {{name}},</p><p>Welcome! We're honoured to support your wellbeing.</p>"),
        ("appointment_reminder", "Appointment Reminder", "Reminder: your upcoming appointment",
         "<p>Hi {{name}},</p><p>This is a reminder of your appointment on {{when}}.</p>"),
    ]
    for key, name, subject, body in templates:
        t = db.execute(select(EmailTemplate).where(EmailTemplate.key == key)).scalar_one_or_none()
        if not t:
            db.add(EmailTemplate(key=key, name=name, subject=subject, html_body=body))
    db.commit()
    logger.info("Seeded site settings and email templates.")


def run() -> None:
    # ensure tables exist even if migrations were not run (dev convenience)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        roles = seed_roles(db)
        seed_users(db, roles)
        seed_assessments(db)
        seed_content(db)
        seed_settings(db)
        logger.info("Seeding complete.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
