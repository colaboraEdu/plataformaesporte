# BetVision AI — Developer Onboarding Guide

## Welcome! 🎉

This guide will get you from zero to contributing in under 30 minutes.

## Prerequisites

- Python 3.12+
- Node.js 20+
- Docker & Docker Compose
- Git
- VS Code (recommended) with extensions: Python, ESLint, Prettier, Tailwind CSS

## Setup (5 minutes)

```bash
# 1. Clone
git clone <repo-url> && cd plataforma-esporte

# 2. Install everything
make install

# 3. Start databases
make db-up

# 4. Setup database
make db-migrate
make db-seed

# 5. Start development
make dev
```

Open http://localhost:3100 (frontend) and http://localhost:8000/docs (API).

## Project Structure

```
plataforma-esporte/
├── backend/app/
│   ├── api/v1/        # REST endpoints (18 routers)
│   ├── core/           # Config, security, database, middleware
│   ├── models/         # SQLAlchemy models (42 tables)
│   ├── schemas/        # Pydantic validation
│   ├── services/       # Business logic (17 services)
│   ├── tasks/          # Celery async tasks
│   └── ml/models/      # ML models (6 implementations)
├── frontend/src/
│   ├── app/            # Next.js pages (31 routes)
│   ├── components/     # Reusable UI components
│   ├── lib/            # API client, utils, i18n
│   └── stores/         # Zustand state management
├── infra/              # Terraform, K8s, scripts
├── docker/             # Docker compose, Nginx, Grafana
└── docs/               # ADRs, runbooks, guides
```

## Development Workflow

### 1. Create a branch
```bash
git checkout -b feature/my-feature
```

### 2. Write code
- Backend: Follow FastAPI patterns in `api/v1/`. Services in `services/`. Models in `models/`.
- Frontend: Pages in `app/(dashboard)/`. Components in `components/`.

### 3. Test
```bash
make test          # All tests
make test-backend  # Backend only
make test-frontend # Frontend only
```

### 4. Lint & Format
```bash
make lint    # Check style
make format  # Auto-fix style
```

### 5. Commit
```bash
git add -A
git commit -m "feat: add feature description"
```

### 6. Push & PR
```bash
git push origin feature/my-feature
# Create PR on GitHub
```

## Key Conventions

### Backend
- **Naming**: snake_case for Python, PascalCase for classes
- **Types**: Always use type hints. mypy strict mode.
- **Errors**: Raise HTTPException with clear messages
- **Logging**: structlog with JSON format
- **Testing**: pytest with async support. 1 test file per module.

### Frontend
- **Naming**: PascalCase for components, camelCase for functions
- **Types**: TypeScript strict mode. No `any`.
- **State**: Zustand for global, React Query for server state
- **Styling**: Tailwind CSS with `cn()` utility. No inline styles.

### Git Commits
```
feat: add new feature
fix: fix bug
docs: update documentation
test: add tests
refactor: restructure code
chore: build, deps, config
```

## Testing Strategy

| Level | Tool | Coverage Target |
|---|---|---|
| Unit | pytest + vitest | 80%+ |
| Integration | pytest + httpx | Critical paths |
| E2E | Playwright | Happy paths |

## Common Tasks

```bash
# Add new API endpoint
1. Create service in backend/app/services/
2. Create router in backend/app/api/v1/
3. Register in backend/app/main.py
4. Add tests in backend/tests/

# Add new page
1. Create page.tsx in frontend/src/app/(dashboard)/
2. Add to sidebar in components/layout/sidebar.tsx
3. Add tests in src/__tests__/

# Database change
1. Update model in backend/app/models/
2. make db-migrate-new
3. Update seeds if needed
```

## Questions?

- **Tech Lead**: tech-lead@betvision.ai
- **Docs**: `/docs/` directory
- **API Reference**: http://localhost:8000/docs
