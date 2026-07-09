"""Content management (CMS) endpoints for admins/editors."""
from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from slugify import slugify
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import require_permissions
from app.core.exceptions import NotFoundError
from app.core.rbac import Permission
from app.models.content import (
    FAQ,
    BlogPost,
    CareerPosting,
    Resource,
    Service,
    Testimonial,
)
from app.models.enums import BlogStatus
from app.models.user import User
from app.schemas.common import Message
from app.schemas.content import (
    BlogPostIn,
    BlogPostOut,
    BlogPostUpdate,
    CareerIn,
    CareerOut,
    FAQIn,
    FAQOut,
    ResourceIn,
    ResourceOut,
    ServiceIn,
    ServiceOut,
    TestimonialIn,
    TestimonialOut,
)

router = APIRouter(prefix="/cms", tags=["CMS"])

_cms = require_permissions(Permission.CMS_MANAGE)
_blog = require_permissions(Permission.BLOG_MANAGE)


def _unique_slug(db: Session, model, base: str) -> str:
    slug = slugify(base)[:180] or "item"
    candidate = slug
    i = 1
    while db.execute(select(model).where(model.slug == candidate)).scalar_one_or_none():
        i += 1
        candidate = f"{slug}-{i}"
    return candidate


# --- Services ------------------------------------------------------------- #
@router.post("/services", response_model=ServiceOut, status_code=201)
def create_service(payload: ServiceIn, db: Session = Depends(get_db), _: User = Depends(_cms)):
    data = payload.model_dump()
    data["slug"] = data.get("slug") or _unique_slug(db, Service, payload.name)
    svc = Service(**data)
    db.add(svc)
    db.commit()
    db.refresh(svc)
    return svc


@router.put("/services/{service_id}", response_model=ServiceOut)
def update_service(service_id: int, payload: ServiceIn, db: Session = Depends(get_db), _: User = Depends(_cms)):
    svc = db.get(Service, service_id)
    if not svc:
        raise NotFoundError("Service not found.")
    for field, value in payload.model_dump().items():
        setattr(svc, field, value)
    db.commit()
    db.refresh(svc)
    return svc


@router.delete("/services/{service_id}", response_model=Message)
def delete_service(service_id: int, db: Session = Depends(get_db), _: User = Depends(_cms)):
    svc = db.get(Service, service_id)
    if not svc:
        raise NotFoundError("Service not found.")
    svc.is_active = False
    db.commit()
    return Message(message="Service archived.")


# --- Blog ----------------------------------------------------------------- #
@router.get("/blog", response_model=list[BlogPostOut])
def list_all_posts(db: Session = Depends(get_db), _: User = Depends(_blog)):
    return db.execute(select(BlogPost).order_by(BlogPost.created_at.desc())).scalars().all()


@router.post("/blog", response_model=BlogPostOut, status_code=201)
def create_post(payload: BlogPostIn, db: Session = Depends(get_db), user: User = Depends(_blog)):
    data = payload.model_dump()
    post = BlogPost(
        slug=_unique_slug(db, BlogPost, payload.title),
        author_id=user.id,
        **data,
    )
    if post.status == BlogStatus.PUBLISHED and not post.published_at:
        post.published_at = datetime.now(UTC)
    post.reading_minutes = max(1, len((payload.content or "").split()) // 200)
    db.add(post)
    db.commit()
    db.refresh(post)
    return post


@router.put("/blog/{post_id}", response_model=BlogPostOut)
def update_post(post_id: int, payload: BlogPostUpdate, db: Session = Depends(get_db), _: User = Depends(_blog)):
    post = db.get(BlogPost, post_id)
    if not post:
        raise NotFoundError("Post not found.")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(post, field, value)
    if post.status == BlogStatus.PUBLISHED and not post.published_at:
        post.published_at = datetime.now(UTC)
    db.commit()
    db.refresh(post)
    return post


@router.delete("/blog/{post_id}", response_model=Message)
def delete_post(post_id: int, db: Session = Depends(get_db), _: User = Depends(_blog)):
    post = db.get(BlogPost, post_id)
    if not post:
        raise NotFoundError("Post not found.")
    post.status = BlogStatus.ARCHIVED
    db.commit()
    return Message(message="Post archived.")


# --- Resources ------------------------------------------------------------ #
@router.post("/resources", response_model=ResourceOut, status_code=201)
def create_resource(payload: ResourceIn, db: Session = Depends(get_db), _: User = Depends(_cms)):
    r = Resource(slug=_unique_slug(db, Resource, payload.title), **payload.model_dump())
    db.add(r)
    db.commit()
    db.refresh(r)
    return r


@router.put("/resources/{resource_id}", response_model=ResourceOut)
def update_resource(resource_id: int, payload: ResourceIn, db: Session = Depends(get_db), _: User = Depends(_cms)):
    r = db.get(Resource, resource_id)
    if not r:
        raise NotFoundError("Resource not found.")
    for field, value in payload.model_dump().items():
        setattr(r, field, value)
    db.commit()
    db.refresh(r)
    return r


@router.delete("/resources/{resource_id}", response_model=Message)
def delete_resource(resource_id: int, db: Session = Depends(get_db), _: User = Depends(_cms)):
    r = db.get(Resource, resource_id)
    if not r:
        raise NotFoundError("Resource not found.")
    db.delete(r)
    db.commit()
    return Message(message="Resource deleted.")


# --- FAQ ------------------------------------------------------------------ #
@router.post("/faqs", response_model=FAQOut, status_code=201)
def create_faq(payload: FAQIn, db: Session = Depends(get_db), _: User = Depends(_cms)):
    faq = FAQ(**payload.model_dump())
    db.add(faq)
    db.commit()
    db.refresh(faq)
    return faq


@router.put("/faqs/{faq_id}", response_model=FAQOut)
def update_faq(faq_id: int, payload: FAQIn, db: Session = Depends(get_db), _: User = Depends(_cms)):
    faq = db.get(FAQ, faq_id)
    if not faq:
        raise NotFoundError("FAQ not found.")
    for field, value in payload.model_dump().items():
        setattr(faq, field, value)
    db.commit()
    db.refresh(faq)
    return faq


@router.delete("/faqs/{faq_id}", response_model=Message)
def delete_faq(faq_id: int, db: Session = Depends(get_db), _: User = Depends(_cms)):
    faq = db.get(FAQ, faq_id)
    if not faq:
        raise NotFoundError("FAQ not found.")
    db.delete(faq)
    db.commit()
    return Message(message="FAQ deleted.")


# --- Testimonials --------------------------------------------------------- #
@router.post("/testimonials", response_model=TestimonialOut, status_code=201)
def create_testimonial(payload: TestimonialIn, db: Session = Depends(get_db), _: User = Depends(_cms)):
    t = Testimonial(**payload.model_dump())
    db.add(t)
    db.commit()
    db.refresh(t)
    return t


@router.delete("/testimonials/{testimonial_id}", response_model=Message)
def delete_testimonial(testimonial_id: int, db: Session = Depends(get_db), _: User = Depends(_cms)):
    t = db.get(Testimonial, testimonial_id)
    if not t:
        raise NotFoundError("Testimonial not found.")
    db.delete(t)
    db.commit()
    return Message(message="Testimonial deleted.")


# --- Careers -------------------------------------------------------------- #
@router.post("/careers", response_model=CareerOut, status_code=201)
def create_career(payload: CareerIn, db: Session = Depends(get_db), _: User = Depends(_cms)):
    c = CareerPosting(slug=_unique_slug(db, CareerPosting, payload.title), **payload.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@router.put("/careers/{career_id}", response_model=CareerOut)
def update_career(career_id: int, payload: CareerIn, db: Session = Depends(get_db), _: User = Depends(_cms)):
    c = db.get(CareerPosting, career_id)
    if not c:
        raise NotFoundError("Position not found.")
    for field, value in payload.model_dump().items():
        setattr(c, field, value)
    db.commit()
    db.refresh(c)
    return c


@router.delete("/careers/{career_id}", response_model=Message)
def delete_career(career_id: int, db: Session = Depends(get_db), _: User = Depends(_cms)):
    c = db.get(CareerPosting, career_id)
    if not c:
        raise NotFoundError("Position not found.")
    c.is_open = False
    db.commit()
    return Message(message="Position closed.")
