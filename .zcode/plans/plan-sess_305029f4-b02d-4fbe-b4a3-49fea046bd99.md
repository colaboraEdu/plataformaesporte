# Plano de Desenvolvimento — BetVision AI

## Escopo: Fase 1 (Fundação) + Fase 2 (MVP Analítico) + Hermes Agent Básico

---

## 🏗️ Arquitetura e Stack

| Camada | Tecnologia |
|---|---|
| Frontend | Next.js 14 + React 18 + TypeScript + Tailwind CSS + shadcn/ui + Recharts |
| Backend | Python 3.12 + FastAPI + SQLAlchemy 2.0 + Pydantic v2 + Alembic |
| Banco | PostgreSQL 16 |
| Cache/Filas | Redis + Celery |
| ML | scikit-learn + XGBoost + LightGBM + numpy/scipy |
| MLOps | MLflow |
| Agente IA | LangChain + OpenAI API (Hermes Agent) |
| Infra | Docker + Docker Compose |
| CI/CD | GitHub Actions |

---

## 📁 Estrutura de Diretórios

```
plataforma-esporte/
├── frontend/                    # Next.js App Router
│   ├── src/
│   │   ├── app/
│   │   │   ├── (marketing)/     # Landing page, planos
│   │   │   ├── (auth)/          # Login, cadastro, MFA, recuperação
│   │   │   ├── (dashboard)/     # Dashboard, oportunidades, jogos, partidas
│   │   │   ├── (admin)/         # Painel administrativo
│   │   │   └── api/             # BFF API routes
│   │   ├── components/
│   │   │   ├── ui/              # Design system (shadcn/ui)
│   │   │   ├── dashboard/       # Widgets modulares e reorganizáveis
│   │   │   ├── opportunities/   # Cartões de oportunidade, ranking
│   │   │   ├── matches/         # Detalhes da partida, comparativo
│   │   │   ├── filters/         # Motor de filtros combináveis
│   │   │   ├── charts/          # Recharts wrappers (radar, xG, odds)
│   │   │   ├── hermes/          # Chat com Hermes Agent
│   │   │   └── layout/          # Sidebar, header, breadcrumbs
│   │   ├── lib/                 # API client, utils, constants
│   │   ├── hooks/               # useAuth, useOpportunities, useFilters
│   │   ├── stores/              # Zustand (auth, filters, preferences)
│   │   └── styles/              # Tailwind + tema claro/escuro
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── api/v1/              # Rotas REST versionadas
│   │   │   ├── auth.py          # OAuth2/JWT, MFA
│   │   │   ├── users.py
│   │   │   ├── competitions.py
│   │   │   ├── matches.py
│   │   │   ├── odds.py
│   │   │   ├── predictions.py
│   │   │   ├── opportunities.py
│   │   │   ├── strategies.py
│   │   │   ├── backtesting.py
│   │   │   ├── alerts.py
│   │   │   └── hermes.py        # Hermes Agent endpoints
│   │   ├── core/
│   │   │   ├── config.py        # Settings, env vars
│   │   │   ├── security.py      # JWT, hashing, RBAC
│   │   │   ├── deps.py          # FastAPI dependencies
│   │   │   └── database.py      # Session, engine
│   │   ├── models/              # SQLAlchemy (40+ entidades)
│   │   ├── schemas/             # Pydantic v2
│   │   ├── services/            # Lógica de negócio
│   │   │   ├── auth_service.py
│   │   │   ├── match_service.py
│   │   │   ├── odds_service.py
│   │   │   ├── prediction_service.py
│   │   │   ├── opportunity_service.py
│   │   │   ├── strategy_service.py
│   │   │   ├── backtesting_service.py
│   │   │   └── hermes_service.py
│   │   ├── tasks/               # Celery (ingestão, previsões, alertas)
│   │   └── ml/                  # Modelos ML
│   │       ├── models/          # Poisson, Elo, XGBoost
│   │       ├── features/        # Feature engineering
│   │       ├── calibration.py   # Platt scaling, isotonic
│   │       └── explainability.py # SHAP, importância
│   ├── alembic/                 # Migrations
│   ├── seeds/                   # Dados mock (times, campeonatos, odds)
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
│
├── docker/
│   ├── docker-compose.yml       # PostgreSQL + Redis + Backend + Frontend
│   └── nginx/nginx.conf
│
├── .github/workflows/           # CI/CD (lint, test, build)
├── docs/                        # ADRs, API spec, data model
└── README.md
```

---

## 🔴 FASE 1 — Fundação (Iterações 1-4)

### Iteração 1.1: Setup do Projeto e Infraestrutura
- Inicializar monorepo com estrutura de diretórios
- Configurar Docker Compose (PostgreSQL 16, Redis 7, backend, frontend, nginx)
- Configurar Alembic, migrations iniciais
- Setup ESLint, Prettier, Black, ruff, mypy
- GitHub Actions: CI básico (lint, type-check)

### Iteração 1.2: Modelos de Dados Core
- Implementar 20+ entidades SQLAlchemy prioritárias:
  - User, Role, Permission, Subscription, Plan
  - Country, Competition, Season, Team, Player, Match, Stadium, Referee
  - Market, Selection, Bookmaker, OddsSnapshot
- Migrations Alembic
- Seeds: campeonatos brasileiros e europeus, times principais, partidas
- Seeds: odds simuladas realistas

### Iteração 1.3: Autenticação e Autorização
- OAuth2 + JWT (access token curto + refresh token)
- Endpoints: register, login, refresh, logout, forgot-password, reset-password
- MFA via TOTP (setup, verify, backup codes)
- RBAC: Visitante, Gratuito, Premium, Analista, Admin
- Rate limiting, brute-force protection
- CSRF, CSP headers

### Iteração 1.4: Catálogo Esportivo + Admin API
- CRUD completo: países, campeonatos, temporadas, equipes, jogadores, estádios, árbitros
- Endpoints de listagem com paginação e filtros
- Painel admin básico (gerenciar usuários, planos, catálogo)
- Sistema de importação/exportação CSV
- Logs de auditoria

---

## 🟡 FASE 2 — MVP Analítico (Iterações 5-8)

### Iteração 2.1: Frontend — Design System + Landing Page (usando `impeccable`)
- **Skill `impeccable`**: Criar design system completo
  - Tokens de design (cores, tipografia, espaçamento, sombras)
  - Tema claro e escuro
  - Componentes base (Button, Card, Input, Select, Badge, Tooltip, Modal, Table, Tabs)
  - Layout shell (sidebar colapsável, header, breadcrumbs)
- Landing page premium com:
  - Hero section, recursos, planos, depoimentos, FAQ
  - Demonstração interativa de análises
  - Responsivo, acessível WCAG AA

### Iteração 2.2: Frontend — Autenticação + Dashboard
- Páginas: login, cadastro, recuperação de senha, MFA, onboarding
- Dashboard com widgets modulares:
  - Melhores oportunidades do dia
  - Partidas com maior EV
  - Jogos ao vivo
  - Resumo de desempenho
  - Widgets reorganizáveis (drag & drop)
- Proteção de rotas por perfil
- Skeletons e estados de loading

### Iteração 2.3: Modelos ML Base
- Implementar modelos no backend:
  - **Poisson**: para gols (Over/Under, placar exato, ambas marcam)
  - **Elo Rating**: força relativa das equipes
  - **Regressão Logística**: probabilidade 1X2
- Pipeline de feature engineering:
  - Features: forma recente, ataque/defesa, casa/fora, xG, desfalques
  - Normalização e tratamento de missing values
- Treinamento com dados históricos (seeds)
- MLflow para versionamento e tracking
- Endpoints: `/predictions/match/{id}`, `/predictions/batch`

### Iteração 2.4: Cálculos Fundamentais + Motor de Oportunidades
- Probabilidade implícita (a partir de odds decimais)
- Remoção de margem (overround): normalização proporcional + método de Shin
- Valor Esperado (EV): P(modelo) × odd × stake
- BetVision Score (0-100): combinando EV, confiança, qualidade, estabilidade
- Índice de Risco: variância, volatilidade, divergência entre modelos
- Motor de ranking: filtrar → calcular → ordenar → explicar
- Endpoints: `/opportunities`, `/opportunities/{id}`

### Iteração 2.5: Frontend — Oportunidades e Partidas
- Página de Oportunidades com:
  - Sistema de filtros combináveis (data, país, campeonato, mercado, odds, prob, EV)
  - Filtros salvos e persistentes por usuário
  - Tabela/cards de ranking com ordenação múltipla
  - Cartão de Oportunidade (score, EV, confiança, risco, explicação)
- Tela Detalhada da Partida:
  - Visão geral (times, campeonato, estádio, clima, árbitro)
  - Comparativo estatístico lado a lado (radar chart)
  - Gráficos: evolução de xG, distribuição de placares, odds history
  - Mercados disponíveis com probabilidades e recomendações
  - Explicação por mercado

### Iteração 2.6: Estratégias, Backtesting e Histórico
- CRUD de estratégias (regras: mercado, odd min/max, prob min, EV min, confiança min, risco max)
- Backtesting engine:
  - Configuração: período, campeonatos, mercados, stake, banca inicial
  - Métricas: acertos, ROI, Yield, drawdown, Sharpe, CLV
  - Prevenção de vieses (look-ahead, survivorship, data leakage)
- Histórico do usuário:
  - Previsões passadas com resultados
  - Métricas de desempenho (ROI, taxa de acerto, drawdown)
  - Filtros por período, campeonato, mercado

### Iteração 2.7: Alertas e Notificações
- Sistema de alertas configuráveis:
  - Gatilhos: nova oportunidade, odd acima/abaixo, queda/aumento, escalação, lesão
  - Canais: central interna, email, push (Web Push API)
- Templates de notificação
- Fila de processamento via Celery

### Iteração 2.8: Hermes Agent Básico (MVP)
- Chat em linguagem natural integrado ao dashboard
- Capacidades MVP:
  - "Quais os 3 jogos de hoje com maior EV?"
  - "Compare Palmeiras x Flamengo"
  - "Explique por que esta recomendação recebeu Score 94"
  - "Mostre partidas com confiança acima de 85%"
- Arquitetura:
  - LangChain + function calling para consultar APIs internas
  - Contexto: dados da partida, previsões, odds, estatísticas
  - Respostas sempre citando fontes, probabilidades, limitações
- Restrições: não promete lucros, não garante resultados, reforça jogo responsável
- UI: painel lateral deslizante com chat

---

## 🛠️ Skills e Plugins Utilizados

| Skill | Uso | Fase |
|---|---|---|
| **impeccable** | Design system, landing page, dashboard UI, cartões de oportunidade, tema claro/escuro, acessibilidade | 2.1, 2.2, 2.5 |
| **document-skills:pdf** | Relatórios de backtesting, desempenho, histórico exportáveis | 2.6 |
| **browser-use:web-gui-tester** | Testes E2E visuais após cada iteração de frontend | 2.2, 2.5, 2.7, 2.8 |
| **skill-creator** | Skills customizadas: `generate-migration`, `create-crud`, `run-backtest`, `seed-data` | 1.1+ |

---

## 📊 Entregáveis por Iteração

| Iteração | Entregáveis Principais | Duração Estimada |
|---|---|---|
| 1.1 | Docker, CI/CD, estrutura, migrations | 3-4 dias |
| 1.2 | 20+ entidades, seeds, dados mock | 3-4 dias |
| 1.3 | Auth completa (JWT, MFA, RBAC, rate limiting) | 4-5 dias |
| 1.4 | Catálogo CRUD + admin API + auditoria | 3-4 dias |
| 2.1 | Design system + landing page (`impeccable`) | 4-5 dias |
| 2.2 | Auth pages + dashboard com widgets | 4-5 dias |
| 2.3 | Modelos ML (Poisson, Elo, LogReg) + MLflow | 5-6 dias |
| 2.4 | EV, score, ranking engine | 4-5 dias |
| 2.5 | Oportunidades + tela da partida (`impeccable`) | 5-6 dias |
| 2.6 | Estratégias + backtesting + histórico | 4-5 dias |
| 2.7 | Alertas + notificações | 3-4 dias |
| 2.8 | Hermes Agent básico | 4-5 dias |

**Total estimado: ~8-10 semanas**

---

## 🔒 Qualidade e Padrões

- **Código**: SOLID, Clean Architecture, tipagem estrita (Python mypy strict, TypeScript strict)
- **Testes**: pytest (backend), Vitest + Testing Library (frontend), mínimo 80% cobertura em serviços core
- **Segurança**: OWASP Top 10 mitigado, secrets via env vars, HTTPS/TLS, auditoria completa
- **LGPD**: Consentimento, exportação, exclusão, anonimização, política de privacidade
- **API**: OpenAPI 3.1 documentada, versionada, rate limited, paginada
- **Jogo Responsável**: Avisos visíveis, limites de exposição, alertas de risco, pausa voluntária, links de apoio