# Architecture Decision Records (ADRs)

## ADR-001: Monolito Modular (Fase 1) → Microsserviços (Fase 2)
**Status**: Accepted | **Date**: 2026-08-03

**Context**: A especificação (§25) define 20 microsserviços independentes. Para MVP, precisamos entregar rápido com equipe reduzida.

**Decision**: Começar com monólito modular (FastAPI) com domínios claramente separados por módulos. Migrar para microsserviços na Fase 2 quando:
- Base de usuários > 1.000
- Necessidade de escala independente por domínio
- Equipe > 5 desenvolvedores

**Consequences**: 
- ✅ Entrega rápida, menos complexidade operacional
- ✅ Domínios já separados facilitam extração futura
- ❌ Escala acoplada, implantações coordenadas

---

## ADR-002: PostgreSQL como Primary DB + ClickHouse para Analytics
**Status**: Accepted | **Date**: 2026-08-03

**Context**: Precisamos de consistência transacional (usuários, assinaturas) e performance analítica (odds históricas, estatísticas).

**Decision**: PostgreSQL para dados operacionais. ClickHouse para time-series (odds snapshots, eventos de partidas). Redis para cache e filas.

**Alternatives Considered**: 
- MongoDB: schema flexível mas sem transações ACID
- TimescaleDB: bom para time-series mas menos maduro que ClickHouse para analytics

---

## ADR-003: JWT + Refresh Token para Autenticação
**Status**: Accepted | **Date**: 2026-08-03

**Context**: APIs REST, GraphQL e WebSocket precisam de autenticação stateless.

**Decision**: JWT access token (30min) + refresh token (7d). RBAC via claims. MFA via TOTP. API Keys para acesso programático.

**Security**: Tokens assinados com HS256 (dev) / RS256 (prod). Refresh tokens com hash armazenado para revogação.

---

## ADR-004: Python (FastAPI) Backend + TypeScript (Next.js) Frontend
**Status**: Accepted | **Date**: 2026-07-30

**Decision**: Stack definida na especificação §24. Python para ML/data science. TypeScript para type safety no frontend. FastAPI para performance async. Next.js para SSR/PWA.

---

## ADR-005: Modelos Ensemble com Weighted Average → Stacking
**Status**: Accepted | **Date**: 2026-08-03

**Decision**: MVP usa média ponderada com pesos por mercado. Fase 2 migra para stacking com meta-modelo (regressão logística). Pesos atualizados por desempenho recente (Brier Score, janela 30 dias).

**MLOps**: MLflow para tracking. Champion/Challenger para deployment seguro. Shadow deploy para avaliação sem impacto.

---

## ADR-006: Rate Limiting — In-Memory → Redis
**Status**: Accepted | **Date**: 2026-08-03

**Decision**: MVP usa rate limiting in-memory (simples, sem dependência extra). Produção migra para Redis (compartilhado entre instâncias). Limites: 100 req/min para API pública, 300 req/min para autenticados, 1000 req/min para premium.

---

## ADR-007: Feature Flags — Arquivo → DB → LaunchDarkly
**Status**: Accepted | **Date**: 2026-08-03

**Decision**: MVP usa dicionário in-memory. Staging migra para DB (PostgreSQL). Produção avalia LaunchDarkly para rollouts percentuais e A/B testing.
