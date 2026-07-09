.PHONY: help up down logs seed migrate backend frontend test lint fmt

help:
	@echo "Harrison Mental Institution — developer commands"
	@echo "  make up        - start the full stack with docker compose"
	@echo "  make down      - stop the stack"
	@echo "  make logs      - tail all service logs"
	@echo "  make migrate   - run backend database migrations"
	@echo "  make seed      - seed the database"
	@echo "  make backend   - run backend dev server (uvicorn --reload)"
	@echo "  make frontend  - run frontend dev server (next dev)"
	@echo "  make test      - run backend tests"
	@echo "  make lint      - run backend ruff + frontend lint"

up:
	docker compose up --build

down:
	docker compose down

logs:
	docker compose logs -f

migrate:
	cd backend && alembic upgrade head

seed:
	cd backend && python -m app.seed

backend:
	cd backend && uvicorn app.main:app --reload

frontend:
	cd frontend && npm run dev

test:
	cd backend && pytest -q

lint:
	cd backend && ruff check app
	cd frontend && npm run lint
