"""CMS content schemas."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field

from app.models.enums import BlogStatus, ContactStatus, ResourceType
from app.schemas.common import ORMModel


# --- Services ------------------------------------------------------------- #
class ServiceOut(ORMModel):
    id: int
    slug: str
    name: str
    short_description: str
    description: str
    icon: str
    category: str
    hero_image_url: str | None
    base_price: float
    is_active: bool
    approaches: list = []
    symptoms: list = []


class ServiceIn(BaseModel):
    slug: str
    name: str
    short_description: str = ""
    description: str = ""
    icon: str = "brain"
    category: str = "general"
    hero_image_url: str | None = None
    base_price: float = 100.0
    is_active: bool = True
    approaches: list[str] = []
    symptoms: list[str] = []
    order: int = 0


# --- Blog ----------------------------------------------------------------- #
class BlogCategoryOut(ORMModel):
    id: int
    slug: str
    name: str
    description: str


class BlogPostOut(ORMModel):
    id: int
    slug: str
    title: str
    excerpt: str
    content: str
    cover_image_url: str | None
    author_id: int | None
    category_id: int | None
    status: BlogStatus
    is_featured: bool
    tags: list = []
    seo_title: str | None
    seo_description: str | None
    reading_minutes: int
    view_count: int
    published_at: datetime | None
    created_at: datetime


class BlogPostIn(BaseModel):
    title: str
    excerpt: str = ""
    content: str = ""
    cover_image_url: str | None = None
    category_id: int | None = None
    status: BlogStatus = BlogStatus.DRAFT
    is_featured: bool = False
    tags: list[str] = []
    seo_title: str | None = None
    seo_description: str | None = None
    scheduled_for: datetime | None = None


class BlogPostUpdate(BlogPostIn):
    title: str | None = None


# --- Resources ------------------------------------------------------------ #
class ResourceOut(ORMModel):
    id: int
    slug: str
    title: str
    summary: str
    body: str
    resource_type: ResourceType
    media_url: str | None
    thumbnail_url: str | None
    is_published: bool
    tags: list = []
    created_at: datetime


class ResourceIn(BaseModel):
    title: str
    summary: str = ""
    body: str = ""
    resource_type: ResourceType = ResourceType.ARTICLE
    media_url: str | None = None
    thumbnail_url: str | None = None
    is_published: bool = True
    tags: list[str] = []


# --- FAQ / Testimonials / Careers / Contact ------------------------------- #
class FAQOut(ORMModel):
    id: int
    question: str
    answer: str
    category: str
    order: int
    is_published: bool


class FAQIn(BaseModel):
    question: str
    answer: str
    category: str = "general"
    order: int = 0
    is_published: bool = True


class TestimonialOut(ORMModel):
    id: int
    author_name: str
    author_role: str
    quote: str
    rating: int
    avatar_url: str | None
    is_published: bool


class TestimonialIn(BaseModel):
    author_name: str
    author_role: str = "Patient"
    quote: str
    rating: int = Field(5, ge=1, le=5)
    avatar_url: str | None = None
    is_published: bool = True


class CareerOut(ORMModel):
    id: int
    slug: str
    title: str
    department: str
    location: str
    employment_type: str
    description: str
    requirements: list = []
    is_open: bool


class CareerIn(BaseModel):
    title: str
    department: str = "Clinical"
    location: str = "Remote"
    employment_type: str = "Full-time"
    description: str = ""
    requirements: list[str] = []
    is_open: bool = True


class JobApplicationIn(BaseModel):
    full_name: str
    email: EmailStr
    phone: str | None = None
    cover_letter: str = ""
    resume_url: str | None = None


class ContactIn(BaseModel):
    name: str
    email: EmailStr
    phone: str | None = None
    subject: str = ""
    message: str


class ContactOut(ORMModel):
    id: int
    name: str
    email: EmailStr
    phone: str | None
    subject: str
    message: str
    status: ContactStatus
    created_at: datetime
