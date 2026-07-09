# Architecture

Harrison Mental Institution is a modular, clean-architecture SaaS platform split
into a **FastAPI** backend and a **Next.js** frontend, backed by **PostgreSQL**
and **Redis**, orchestrated with **Docker** behind an **Nginx** gateway.

```
                    ┌─────────────┐
   Browser  ──────▶ │    Nginx    │ :8080
                    └──────┬──────┘
                 /api,/ws  │  everything else
              ┌───────────┴───────────┐
              ▼                        ▼
     ┌─────────────────┐      ┌─────────────────┐
     │  FastAPI (8000) │      │  Next.js (3000) │
     └───┬────────┬────┘      └─────────────────┘
         │        │
   ┌─────▼──┐  ┌──▼──────┐   ┌──────────────┐
   │Postgres│  │  Redis  │◀──│ Celery worker │
   └────────┘  └─────────┘   └──────────────┘
```

## Backend layering (Clean Architecture)

| Layer        | Directory          | Responsibility                                            |
|--------------|--------------------|-----------------------------------------------------------|
| Core         | `app/core`         | Config, DB engine, security, RBAC, logging, exceptions, DI |
| Domain models| `app/models`       | SQLAlchemy ORM entities (no business logic)               |
| Schemas      | `app/schemas`      | Pydantic request/response contracts                       |
| Services     | `app/services`     | Framework-independent business logic                      |
| AI           | `app/ai`           | Claude-backed assistants (support + admin suite)          |
| API          | `app/api/v1`       | Thin HTTP layer: routers → services                       |

Dependencies point **inward**: `api → services → models/core`. The HTTP layer
never contains business rules; services never import FastAPI.

## Key domains

- **Auth & RBAC** — JWT access/refresh with rotation, email verification, TOTP
  2FA + backup codes, Google/Microsoft OAuth, granular permission checks via
  dependency factories (`require_roles`, `require_permissions`).
- **Assessment engine** — Templates → questions → submissions with a mandatory
  **administrator/clinician review workflow**. Scores are computed internally and
  never shown to patients until a reviewer approves and releases a report.
- **Appointments** — Availability generation, conflict detection, recurring
  bookings, waitlisting, reminders (Celery beat).
- **Messaging** — Conversations with participants, read receipts, attachments,
  transport + optional client-side encryption envelope.
- **Payments** — Provider-agnostic checkout (Stripe/Paystack/Flutterwave) with
  invoices, refunds, insurance claims and webhooks.
- **AI** — Customer-support assistant (public, escalates + crisis-aware) and an
  admin productivity suite (email/report/research/content/document/analytics).
- **CMS/Analytics** — Services, blog, resources, FAQs, testimonials, careers,
  and live analytics aggregation for dashboards and PDF reports.

## Frontend structure

- `src/app/(site)` — public marketing routes wrapped in the site shell.
- `src/app/(auth)` — authentication flows.
- `src/app/dashboard` — patient portal.
- `src/app/therapist` — clinician portal (incl. review center).
- `src/app/admin` — administration (review, users, CMS, analytics, AI workspace).
- `src/components` — UI, layout, marketing, dashboard and AI components.
- `src/lib` — API client (with refresh interceptor), auth store, types, utils.

State: React Query for server state, Zustand for auth/session. Styling: Tailwind
with a Deep-Blue / Soft-Green / White / Light-Gray design system, dark mode and
Framer Motion animations.

## Security posture

RBAC everywhere, audit logging, login history, device/session tracking, password
policy, 2FA, encrypted messaging envelope, security headers/HSTS, rate-limit
configuration, consent capture, and data-retention-friendly modelling. See
[SECURITY.md](SECURITY.md).
