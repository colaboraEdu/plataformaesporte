# BetVision AI — Deployment Checklist

## Pre-Deployment

- [ ] All tests passing (`make test`)
- [ ] Frontend builds without errors (`make build`)
- [ ] Linting clean (`make lint`)
- [ ] Type checking passes (`make typecheck`)
- [ ] Security audit clean (`make security-audit`)
- [ ] Database migrations created and tested (`make db-migrate`)
- [ ] CHANGELOG updated
- [ ] Version bumped in `backend/.env.example` and `frontend/package.json`
- [ ] PR reviewed and approved
- [ ] Staging deployment verified

## Deployment Steps

### Option A: Automated (recommended)
```bash
make release VERSION=1.0.1
```

### Option B: Manual
```bash
# 1. Merge to main
git checkout main && git merge feature/my-feature

# 2. Tag release
git tag -a v1.0.1 -m "Release v1.0.1"

# 3. Push
git push origin main --tags

# 4. CI/CD triggers automatically (.github/workflows/ci.yml)
```

## Post-Deployment Verification

- [ ] Health check: `curl http://localhost:8000/health`
- [ ] Login works: Test login flow
- [ ] Critical endpoints respond:
  - [ ] `GET /api/v1/opportunities?limit=5`
  - [ ] `GET /api/v1/catalog/matches/today`
  - [ ] `POST /api/v1/auth/login`
- [ ] GraphQL works: `POST /graphql`
- [ ] Frontend loads: `http://localhost:3100`
- [ ] Metrics endpoint: `GET /metrics`
- [ ] Health dashboard: `GET /api/v1/health-dashboard`
- [ ] Database migrations applied
- [ ] No error spikes in monitoring
- [ ] Cache warming complete (if applicable)

## Rollback Plan

If deployment causes issues:

### Quick Rollback (< 5 min)
```bash
# Revert to previous tag
git checkout v1.0.0
# Redeploy via CI/CD or manually
```

### Database Rollback
```bash
# Only if schema changes are backward-incompatible
cd backend && alembic downgrade -1
```

### Feature Flag Rollback
```bash
# Disable problematic feature
curl -X PUT "http://localhost:8000/api/v1/advanced/flags/NEW_FEATURE?enabled=false" \
  -H "Authorization: Bearer ADMIN_TOKEN"
```

## Communication

- [ ] Notify team in #deployments Slack channel
- [ ] Update status page if needed
- [ ] Send release notes to enterprise clients (if major release)

## Monitoring (First 24 Hours)

Monitor these metrics closely:
- Error rate (target: < 0.1%)
- p95 latency (target: < 500ms)
- Database connections (target: < 80%)
- Redis memory (target: < 80%)
- New user signups (watch for anomalies)
- API usage patterns
