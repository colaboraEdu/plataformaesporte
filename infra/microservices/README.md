# §25 — Microservices Architecture (20 services)

BetVision AI microservices decomposition as specified in §25 of the architecture.

## Service Map

```
┌─────────────────────────────────────────────────────────────────┐
│                        API Gateway (Nginx/Kong)                  │
├─────────────────────────────────────────────────────────────────┤
│ 1.Auth      2.Users    3.Payments   4.Catalog    5.Ingestion   │
│ 6.Stats     7.Odds      8.Normalize  9.Features  10.Predict    │
│ 11.EV       12.Ranking  13.Strategies 14.Backtest 15.Alerts    │
│ 16.Bankroll 17.Reports  18.Audit     19.Admin    20.API-Public │
├─────────────────────────────────────────────────────────────────┤
│                    Message Bus (RabbitMQ/Kafka)                  │
├─────────────────────────────────────────────────────────────────┤
│              PostgreSQL │ Redis │ ClickHouse │ OpenSearch        │
└─────────────────────────────────────────────────────────────────┘
```

## Service Definitions

### 1. Auth Service (`auth-service`)
- **Port**: 8001
- **Responsibility**: Authentication, JWT, MFA, OAuth, session management
- **DB**: PostgreSQL (users table)
- **Cache**: Redis (token blacklist)

### 2. Users Service (`users-service`)
- **Port**: 8002
- **Responsibility**: User profiles, preferences, roles, permissions
- **DB**: PostgreSQL (user, role, permission tables)

### 3. Payments Service (`payments-service`)
- **Port**: 8003
- **Responsibility**: Plans, subscriptions, Stripe integration, invoices
- **DB**: PostgreSQL (plan, subscription tables)

### 4. Catalog Service (`catalog-service`)
- **Port**: 8004
- **Responsibility**: Countries, competitions, seasons, teams, players, stadiums
- **DB**: PostgreSQL (catalog tables)
- **Cache**: Redis (competition list)

### 5. Ingestion Service (`ingestion-service`)
- **Port**: 8005
- **Responsibility**: Match data, statistics, odds ingestion from providers
- **DB**: PostgreSQL (write), ClickHouse (time-series)
- **Queue**: Celery workers for batch processing

### 6. Statistics Service (`stats-service`)
- **Port**: 8006
- **Responsibility**: Match statistics, team statistics, player statistics
- **DB**: ClickHouse (analytics queries)
- **Cache**: Redis (pre-computed aggregates)

### 7. Odds Service (`odds-service`)
- **Port**: 8007
- **Responsibility**: Odds snapshots, bookmaker management, odds history
- **DB**: ClickHouse (time-series odds data)

### 8. Normalization Service (`normalize-service`)
- **Port**: 8008
- **Responsibility**: Data normalization, deduplication, quality scoring
- **Queue**: Kafka consumers

### 9. Features Service (`features-service`)
- **Port**: 8009
- **Responsibility**: Feature engineering, feature store (Feast), feature serving
- **DB**: PostgreSQL + Redis (feature cache)

### 10. Predictions Service (`predictions-service`)
- **Port**: 8010
- **Responsibility**: ML model inference, model version management
- **DB**: PostgreSQL (prediction, model_version tables)
- **ML**: ONNX Runtime for model serving

### 11. EV Service (`ev-service`)
- **Port**: 8011
- **Responsibility**: Expected Value calculation, Kelly Criterion, margin removal
- **Cache**: Redis (pre-computed EV)

### 12. Ranking Service (`ranking-service`)
- **Port**: 8012
- **Responsibility**: Opportunity ranking, BetVision Score, sorting
- **Cache**: Redis (ranked lists)

### 13. Strategies Service (`strategies-service`)
- **Port**: 8013
- **Responsibility**: Strategy CRUD, rule evaluation, strategy execution
- **DB**: PostgreSQL (strategy, strategy_rule tables)

### 14. Backtesting Service (`backtesting-service`)
- **Port**: 8014
- **Responsibility**: Historical backtesting, Monte Carlo simulation, metrics
- **Queue**: Celery (long-running backtests)

### 15. Alerts Service (`alerts-service`)
- **Port**: 8015
- **Responsibility**: Alert rules, notification dispatch, email/push/Telegram
- **DB**: PostgreSQL (alert, notification tables)
- **Queue**: Celery (async delivery)

### 16. Bankroll Service (`bankroll-service`)
- **Port**: 8016
- **Responsibility**: Bankroll management, transactions, bet recording
- **DB**: PostgreSQL (bankroll, bet_record tables)

### 17. Reports Service (`reports-service`)
- **Port**: 8017
- **Responsibility**: Report generation, PDF/XLSX/CSV exports
- **Queue**: Celery (async generation)

### 18. Audit Service (`audit-service`)
- **Port**: 8018
- **Responsibility**: Audit logging, compliance, LGPD data requests
- **DB**: PostgreSQL (audit_log table) + OpenSearch (searchable logs)

### 19. Admin Service (`admin-service`)
- **Port**: 8019
- **Responsibility**: Admin dashboard, user management, system configuration
- **DB**: PostgreSQL (all tables, read/write)

### 20. Public API Service (`api-public-service`)
- **Port**: 8020
- **Responsibility**: External API, rate limiting, API keys, documentation
- **Gateway**: Kong rate limiting plugin

## Communication Patterns

| Pattern | Usage |
|---|---|
| **Sync REST** | Service-to-service queries (< 200ms) |
| **Async Messaging** | Event publishing (Kafka/RabbitMQ) |
| **gRPC** | High-throughput internal calls (predictions, features) |
| **WebSocket** | Real-time updates (odds, live scores) |

## Deployment (Kubernetes)

Each service is independently deployable with:
- Horizontal Pod Autoscaler (HPA)
- Health checks (liveness/readiness)
- Resource limits
- ConfigMap/Secret separation
- Istio service mesh (optional)
