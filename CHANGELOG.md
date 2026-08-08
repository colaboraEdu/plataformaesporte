# Changelog — BetVision AI

## v1.0.0 (2026-08-03) — Production Release

### 🎉 Features
- **Full SaaS Platform**: REST API, GraphQL, WebSocket
- **Authentication**: JWT, MFA (TOTP), RBAC (5 roles), Google OAuth
- **ML Models**: Poisson, Elo, Monte Carlo (100K sims), EV/Kelly, BetVision Score
- **Dashboard**: 25 pages, PWA, Dark Mode, i18n (pt-BR/en/es)
- **Analytics**: Opportunities ranking, Odds comparison, Multi-bet builder
- **Strategies**: CRUD, configurable rules, Backtesting (ROI/Yield/Drawdown/Sharpe)
- **Bankroll**: Deposits/withdrawals, bet tracking, Kelly Criterion
- **Alerts**: 5 trigger types, in-app/email/push/Telegram/Webhooks
- **Hermes Agent**: AI chat assistant with NLP
- **Admin Panel**: Users, Plans, Models, Audit, Feature Flags, API Keys
- **Infra**: Docker, K8s, Terraform, Prometheus, Grafana, Load Testing (k6)
- **Security**: Rate Limiting, CSP, CSRF, XSS protection, SQL injection prevention
- **Legal**: LGPD, Cookie Consent, Terms of Use, Responsible Gaming
- **SDK**: Python client library

### 🧪 Testing
- 62 tests (42 backend + 20 frontend + E2E Playwright)
- Unit tests for auth, odds, ML models
- Integration tests for all API endpoints
- E2E tests for critical user flows

### 🏗️ Infrastructure
- Terraform (AWS: VPC, EKS, RDS, ElastiCache, S3, CloudFront)
- Kubernetes manifests (Deployments, Services, Ingress, Secrets)
- Database backup/restore automation
- CI/CD via GitHub Actions
- Prometheus metrics + Grafana dashboards
- Health dashboard with real-time monitoring

### 📦 Data
- 42 database tables
- Seeds: 10 countries, 12 competitions, 35 teams, 5,320 odds snapshots
- Data pipeline for automated odds ingestion
- Anomaly detection & model drift monitoring

---

## v0.1.0 (2026-07-30) — Initial Commit
- Project scaffold
- Product specification (42 sections)
