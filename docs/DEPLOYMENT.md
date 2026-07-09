# Deployment Guide

## Prerequisites

- Docker & Docker Compose (recommended), or Python 3.11 + Node 20 + PostgreSQL 16 + Redis 7.
- A configured `.env` (copy from `.env.example`).

## 1. Docker Compose (recommended)

```bash
cp .env.example .env
# edit .env: SECRET_KEY, DB creds, ANTHROPIC_API_KEY, payment keys, SMTP, OAuth…
docker compose up --build -d
```

Compose starts: `db`, `redis`, `backend` (runs migrations + seed automatically),
`worker` (Celery beat/worker), `frontend`, and `nginx`.

| Service   | URL                              |
|-----------|----------------------------------|
| Gateway   | http://localhost:8080            |
| Frontend  | http://localhost:3000            |
| Backend   | http://localhost:8000            |
| API docs  | http://localhost:8000/api/docs   |

Tear down: `docker compose down` (add `-v` to drop the database volume).

## 2. Manual / local

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export $(grep -v '^#' ../.env | xargs)              # or set env vars
alembic upgrade head
python -m app.seed
uvicorn app.main:app --host 0.0.0.0 --port 8000
# optional: celery -A app.worker.celery_app worker --beat --loglevel=info
```

### Frontend

```bash
cd frontend
npm install
npm run build && npm start        # or npm run dev
```

## 3. Production notes

- **Secrets**: set a strong 32+ char `SECRET_KEY`; never reuse the example.
- **TLS**: terminate HTTPS at Nginx or a load balancer; HSTS is enabled when
  `ENVIRONMENT=production`.
- **Database**: use managed PostgreSQL with automated backups; run
  `alembic upgrade head` on deploy. New schema changes:
  `alembic revision --autogenerate -m "msg"`.
- **Object storage**: set `S3_*` for S3/Cloudflare R2; otherwise files are stored
  on the local `media` volume and served at `/media`.
- **Email/SMS**: configure `SMTP_*` and `TWILIO_*`. Without them, messages are
  logged (safe dev fallback).
- **AI**: set `ANTHROPIC_API_KEY`. Without it, assistants return a safe offline
  fallback so the app still runs.
- **Payments**: set provider keys and webhook secrets; point provider webhooks at
  `/api/v1/payments/webhook/{stripe,paystack}`.
- **Scaling**: the backend is stateless — scale horizontally behind Nginx; run
  one Celery beat and N workers.

## 4. CI/CD

`.github/workflows/ci.yml` runs backend lint (ruff), migrations, pytest, frontend
lint/typecheck/build, and Docker image builds on every push/PR to `main`/`develop`.

## 5. Railway (optional)

The repo is Railway-friendly: deploy `backend` and `frontend` as separate services,
add PostgreSQL and Redis plugins, and set the same environment variables. Point the
frontend `NEXT_PUBLIC_API_BASE_URL` at the backend service URL.
