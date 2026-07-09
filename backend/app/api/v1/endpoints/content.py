"""Public content endpoints: services, blog, resources, FAQs, testimonials, careers, contact."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_optional_user
from app.core.exceptions import NotFoundError
from app.models.content import (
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
from app.models.enums import BlogStatus, ResourceType
from app.schemas.common import Message
from app.schemas.content import (
    BlogCategoryOut,
    BlogPostOut,
    CareerOut,
    ContactIn,
    FAQOut,
    JobApplicationIn,
    ResourceOut,
    ServiceOut,
    TestimonialOut,
)

router = APIRouter(tags=["Content"])


# --- Services ------------------------------------------------------------- #
@router.get("/services", response_model=list[ServiceOut])
def list_services(db: Session = Depends(get_db), category: str | None = None):
    stmt = select(Service).where(Service.is_active.is_(True)).order_by(Service.order)
    if category:
        stmt = stmt.where(Service.category == category)
    return db.execute(stmt).scalars().all()


@router.get("/services/{slug}", response_model=ServiceOut)
def get_service(slug: str, db: Session = Depends(get_db)):
    svc = db.execute(select(Service).where(Service.slug == slug)).scalar_one_or_none()
    if not svc:
        raise NotFoundError("Service not found.")
    return svc


# --- Blog ----------------------------------------------------------------- #
@router.get("/blog/categories", response_model=list[BlogCategoryOut])
def blog_categories(db: Session = Depends(get_db)):
    return db.execute(select(BlogCategory)).scalars().all()


@router.get("/blog", response_model=list[BlogPostOut])
def list_blog(
    db: Session = Depends(get_db),
    category: str | None = None,
    tag: str | None = None,
    featured: bool | None = None,
    limit: int = Query(20, le=100),
):
    stmt = (
        select(BlogPost)
        .where(BlogPost.status == BlogStatus.PUBLISHED)
        .order_by(BlogPost.published_at.desc().nullslast())
        .limit(limit)
    )
    if featured is not None:
        stmt = stmt.where(BlogPost.is_featured.is_(featured))
    posts = db.execute(stmt).scalars().all()
    if category:
        cat = db.execute(select(BlogCategory).where(BlogCategory.slug == category)).scalar_one_or_none()
        posts = [p for p in posts if cat and p.category_id == cat.id]
    if tag:
        posts = [p for p in posts if tag in (p.tags or [])]
    return posts


@router.get("/blog/{slug}", response_model=BlogPostOut)
def get_post(slug: str, db: Session = Depends(get_db)):
    post = db.execute(select(BlogPost).where(BlogPost.slug == slug)).scalar_one_or_none()
    if not post or post.status != BlogStatus.PUBLISHED:
        raise NotFoundError("Article not found.")
    post.view_count += 1
    db.commit()
    return post


# --- Resources ------------------------------------------------------------ #
@router.get("/resources", response_model=list[ResourceOut])
def list_resources(db: Session = Depends(get_db), resource_type: ResourceType | None = None):
    stmt = select(Resource).where(Resource.is_published.is_(True)).order_by(Resource.created_at.desc())
    if resource_type:
        stmt = stmt.where(Resource.resource_type == resource_type)
    return db.execute(stmt).scalars().all()


@router.get("/resources/{slug}", response_model=ResourceOut)
def get_resource(slug: str, db: Session = Depends(get_db)):
    r = db.execute(select(Resource).where(Resource.slug == slug)).scalar_one_or_none()
    if not r:
        raise NotFoundError("Resource not found.")
    return r


# --- FAQ / Testimonials --------------------------------------------------- #
@router.get("/faqs", response_model=list[FAQOut])
def list_faqs(db: Session = Depends(get_db), category: str | None = None):
    stmt = select(FAQ).where(FAQ.is_published.is_(True)).order_by(FAQ.order)
    if category:
        stmt = stmt.where(FAQ.category == category)
    return db.execute(stmt).scalars().all()


@router.get("/testimonials", response_model=list[TestimonialOut])
def list_testimonials(db: Session = Depends(get_db)):
    return db.execute(
        select(Testimonial).where(Testimonial.is_published.is_(True))
    ).scalars().all()


# --- Careers -------------------------------------------------------------- #
@router.get("/careers", response_model=list[CareerOut])
def list_careers(db: Session = Depends(get_db)):
    return db.execute(select(CareerPosting).where(CareerPosting.is_open.is_(True))).scalars().all()


@router.get("/careers/{slug}", response_model=CareerOut)
def get_career(slug: str, db: Session = Depends(get_db)):
    c = db.execute(select(CareerPosting).where(CareerPosting.slug == slug)).scalar_one_or_none()
    if not c:
        raise NotFoundError("Position not found.")
    return c


@router.post("/careers/{slug}/apply", response_model=Message, status_code=201)
def apply_career(slug: str, payload: JobApplicationIn, db: Session = Depends(get_db)):
    posting = db.execute(select(CareerPosting).where(CareerPosting.slug == slug)).scalar_one_or_none()
    if not posting or not posting.is_open:
        raise NotFoundError("Position not found or closed.")
    db.add(JobApplication(posting_id=posting.id, **payload.model_dump()))
    db.commit()
    return Message(message="Application received. Thank you for applying.")


# --- Contact -------------------------------------------------------------- #
@router.post("/contact", response_model=Message, status_code=201)
def contact(payload: ContactIn, db: Session = Depends(get_db), _=Depends(get_optional_user)):
    db.add(ContactRequest(**payload.model_dump()))
    db.commit()
    return Message(message="Thank you for reaching out. Our team will respond shortly.")
