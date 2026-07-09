# Harrison Mental Institution — Digital Mental Health Platform

An enterprise-grade, production-ready mental health services platform providing
screening assessments, appointment booking, therapist management, secure
communication, patient records, an educational knowledge center, AI productivity
tooling and full business-management capabilities.

> **Clinical safety principle:** This platform **never diagnoses mental illness**.
> All assessments are screening tools only and every result carries the disclaimer:
> _"This assessment is an educational screening tool and is not a medical diagnosis.
> Please consult a licensed mental health professional for diagnosis and treatment."_

---

## Tech Stack

| Layer            | Technology                                                        |
|------------------|-------------------------------------------------------------------|
| Frontend         | Next.js 14 (App Router), React 18, TypeScript, TailwindCSS, Framer Motion |
| Backend          | FastAPI (Python 3.11), SQLAlchemy 2.0, Pydantic v2, Alembic       |
| Database         | PostgreSQL 16                                                      |
| Cache / Queue    | Redis 7                                                            |
| Auth             | JWT access + refresh, email verification, TOTP 2FA, Google/Microsoft OAuth |
| AI               | Anthropic Claude (customer support + admin productivity suite)     |
| Payments         | Stripe, Paystack, Flutterwave                                     |
| Storage          | S3 / Cloudflare R2 compatible                                     |
| Infra            | Docker, docker-compose, Nginx reverse proxy, GitHub Actions CI/CD |

## Architecture

Clean, modular architecture with a clear separation of concerns:

```
backend/
  app/
    core/        # config, security, database, logging, exceptions, dependencies
    models/      # SQLAlchemy ORM models
    schemas/     # Pydantic request/response schemas
    services/    # business logic (framework-independent)
    api/v1/      # HTTP layer (routers/endpoints)
    ai/          # AI assistants (customer support + admin suite)
    utils/       # cross-cutting helpers
  alembic/       # database migrations
  tests/         # unit + integration tests
frontend/
  app/           # Next.js App Router pages
  components/     # reusable UI + feature components
  lib/           # api client, hooks, stores, utilities
```

## Quick Start (Docker)

```bash
cp .env.example .env          # fill in secrets
docker compose up --build
```

Services:

- Frontend:  http://localhost:3000
- Backend:   http://localhost:8000
- API docs:  http://localhost:8000/api/docs
- Nginx (prod-like gateway): http://localhost:8080

## Local Development

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # (Windows: .venv\Scripts\activate)
pip install -r requirements.txt
alembic upgrade head
python -m app.seed            # seed roles, demo users, services, assessments, blog
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Default Seed Accounts

| Role            | Email                          | Password        |
|-----------------|--------------------------------|-----------------|
| Super Admin     | superadmin@harrison.health     | Passw0rd!Admin  |
| Administrator   | admin@harrison.health          | Passw0rd!Admin  |
| Therapist       | therapist@harrison.health      | Passw0rd!User   |
| Psychiatrist    | psychiatrist@harrison.health   | Passw0rd!User   |
| Receptionist    | receptionist@harrison.health   | Passw0rd!User   |
| Patient         | patient@harrison.health        | Passw0rd!User   |

## Testing

```bash
cd backend
pytest                # unit + integration tests
```

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [API Guide](docs/API.md)
- [Deployment Guide](docs/DEPLOYMENT.md)
- [Security & Compliance](docs/SECURITY.md)

## License

Proprietary — © Harrison Mental Institution.
