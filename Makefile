# BetVision AI — Makefile
# Common operations for development, testing, and deployment

.PHONY: help install dev test build lint clean deploy backup

help: ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# ── Development ──────────────────────────────────────────────────────────

install: ## Install all dependencies
	cd backend && python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt
	cd frontend && npm install

dev: ## Start development servers
	@echo "Starting backend (port 8000) and frontend (port 3100)..."
	cd backend && . .venv/bin/activate && uvicorn app.main:app --reload --port 8000 &
	cd frontend && npm run dev -- -p 3100 &
	@echo "Backend: http://localhost:8000/docs"
	@echo "Frontend: http://localhost:3100"

dev-backend: ## Start backend only
	cd backend && . .venv/bin/activate && uvicorn app.main:app --reload --port 8000

dev-frontend: ## Start frontend only
	cd frontend && npm run dev -- -p 3100

# ── Database ─────────────────────────────────────────────────────────────

db-up: ## Start PostgreSQL and Redis
	docker run -d --name betvision-pg -e POSTGRES_USER=betvision -e POSTGRES_PASSWORD=betvision_dev -e POSTGRES_DB=betvision -p 5433:5432 postgres:16-alpine
	docker run -d --name betvision-rd -p 6381:6379 redis:7-alpine

db-migrate: ## Run database migrations
	cd backend && . .venv/bin/activate && alembic upgrade head

db-migrate-new: ## Create new migration
	cd backend && . .venv/bin/activate && alembic revision --autogenerate -m "auto"

db-seed: ## Seed database
	cd backend && . .venv/bin/activate && python seeds/run.py && python seeds/seed_odds.py

db-reset: ## Reset database (DANGER)
	docker exec betvision-pg psql -U betvision -d betvision -c "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
	$(MAKE) db-migrate db-seed

db-backup: ## Backup database
	./infra/scripts/backup-db.sh development

# ── Testing ──────────────────────────────────────────────────────────────

test: ## Run all tests
	cd backend && . .venv/bin/activate && python -m pytest tests/ -v
	cd frontend && npx vitest run

test-backend: ## Run backend tests only
	cd backend && . .venv/bin/activate && python -m pytest tests/ -v

test-frontend: ## Run frontend tests only
	cd frontend && npx vitest run

test-coverage: ## Run tests with coverage
	cd backend && . .venv/bin/activate && python -m pytest tests/ --cov=app --cov-report=html

# ── Build ────────────────────────────────────────────────────────────────

build: ## Build for production
	cd frontend && npx next build
	@echo "Build complete"

lint: ## Run linters
	cd backend && . .venv/bin/activate && ruff check app/ && black --check app/
	cd frontend && npx next lint

typecheck: ## Run type checking
	cd backend && . .venv/bin/activate && mypy app/ --ignore-missing-imports
	cd frontend && npx tsc --noEmit

format: ## Auto-format code
	cd backend && . .venv/bin/activate && black app/ && ruff check --fix app/
	cd frontend && npx prettier --write 'src/**/*.{ts,tsx}'

# ── Docker ───────────────────────────────────────────────────────────────

docker-build: ## Build Docker images
	docker compose -f docker/docker-compose.yml build

docker-up: ## Start all services via Docker
	docker compose -f docker/docker-compose.yml up -d

docker-down: ## Stop all Docker services
	docker compose -f docker/docker-compose.yml down

# ── Security ─────────────────────────────────────────────────────────────

security-audit: ## Run security audit
	cd backend && . .venv/bin/activate && pip-audit
	cd frontend && npm audit

security-scan: ## Run container security scan
	docker scan betvision-backend || echo "Install Snyk for container scanning"

# ── Deployment ───────────────────────────────────────────────────────────

deploy-staging: ## Deploy to staging
	@echo "Deploying to staging..."
	git push origin staging
	# Trigger CI/CD pipeline

deploy-production: ## Deploy to production (requires confirmation)
	@echo "⚠️  Deploying to PRODUCTION..."
	@read -p "Are you sure? (y/N) " confirm && [ "$$confirm" = "y" ] || exit 1
	git push origin main
	# Trigger CI/CD pipeline

release: ## Create a new release
	@read -p "Version (e.g., 1.0.1): " version; \
	git tag -a "v$$version" -m "Release v$$version"; \
	git push origin "v$$version"; \
	echo "Released v$$version"

# ── Cleanup ──────────────────────────────────────────────────────────────

clean: ## Clean build artifacts
	cd frontend && rm -rf .next out
	cd backend && find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@echo "Cleaned"

clean-all: clean ## Clean everything including dependencies
	cd frontend && rm -rf node_modules
	cd backend && rm -rf .venv
	docker rm -f betvision-pg betvision-rd 2>/dev/null || true
	@echo "All cleaned"
