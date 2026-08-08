# BetVision AI — Plataforma de Inteligência Esportiva

Plataforma SaaS premium de análise estatística avançada para futebol, focada em cálculo de probabilidades, identificação de apostas de valor e apoio à decisão baseado em dados.

> **Aviso**: Esta plataforma é uma ferramenta analítica de apoio à decisão. Não operamos como casa de apostas, não recebemos depósitos, não custodiamos saldo e não intermediaremos transações financeiras. Toda previsão é apresentada como estimativa probabilística, sem garantia de retorno.

---

## 🏗️ Arquitetura

| Camada | Tecnologia |
|---|---|
| Frontend | Next.js 14 + React 18 + TypeScript + Tailwind CSS + shadcn/ui |
| Backend | Python 3.12 + FastAPI + SQLAlchemy 2.0 + Pydantic v2 |
| Banco | PostgreSQL 16 |
| Cache/Filas | Redis + Celery |
| ML | scikit-learn + XGBoost + LightGBM |
| MLOps | MLflow |
| Agente IA | LangChain + OpenAI (Hermes Agent) |
| Infra | Docker + Docker Compose → Kubernetes |

---

## 🚀 Quick Start

### Pré-requisitos

- Docker & Docker Compose
- Node.js 20+ (para desenvolvimento local)
- Python 3.12+ (para desenvolvimento local)

### Subir a plataforma

```bash
# Clonar o repositório
git clone https://github.com/colaboraEdu/plataformaesporte.git
cd plataforma-esporte

# Subir todos os serviços
docker compose -f docker/docker-compose.yml up -d

# Executar migrations
docker compose -f docker/docker-compose.yml exec backend alembic upgrade head

# Popular banco com dados de exemplo
docker compose -f docker/docker-compose.yml exec backend python -m seeds.run
```

Acesse:
- **Frontend**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **Redoc**: http://localhost:8000/redoc

---

## 📁 Estrutura do Projeto

```
plataforma-esporte/
├── frontend/          # Next.js — Interface do usuário
├── backend/           # FastAPI — API e lógica de negócio
│   ├── app/
│   │   ├── api/v1/    # Endpoints REST versionados
│   │   ├── core/      # Config, segurança, banco
│   │   ├── models/    # SQLAlchemy models
│   │   ├── schemas/   # Pydantic schemas
│   │   ├── services/  # Lógica de negócio
│   │   ├── tasks/     # Celery tasks
│   │   └── ml/        # Modelos ML e features
│   ├── alembic/       # Migrations
│   ├── seeds/         # Dados mock
│   └── tests/         # Testes automatizados
├── docker/            # Configurações Docker
├── .github/           # CI/CD workflows
└── docs/              # Documentação técnica
```

---

## 🔒 Funcionalidades (MVP)

- ✅ Dashboard modular com widgets reorganizáveis
- ✅ Sistema de filtros combináveis (data, país, campeonato, mercado, odds, prob, EV)
- ✅ Modelos estatísticos: Poisson, Elo Rating, Regressão Logística
- ✅ Cálculo de probabilidade implícita e remoção de margem (overround)
- ✅ Valor Esperado (EV) e BetVision Score (0-100)
- ✅ Motor de ranking de oportunidades
- ✅ Tela detalhada da partida com comparativo estatístico
- ✅ Estratégias salvas com regras configuráveis
- ✅ Backtesting engine com métricas (ROI, Yield, Drawdown, Sharpe, CLV)
- ✅ Sistema de alertas (email, push, Telegram)
- ✅ Hermes Agent — assistente IA para consultas em linguagem natural
- ✅ Gestão de banca com Kelly Criterion
- ✅ Histórico de previsões e desempenho

---

## 🧪 Desenvolvimento

```bash
# Backend — instalar dependências
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Rodar backend
uvicorn app.main:app --reload

# Frontend — instalar dependências
cd frontend
npm install

# Rodar frontend
npm run dev

# Testes
cd backend && pytest tests/ -v
cd frontend && npm run test
```

---

## 📜 Licença

Propietário. Todos os direitos reservados.

---

## ⚠️ Jogo Responsável

Esta plataforma é uma ferramenta de análise. Apostas esportivas envolvem risco financeiro. Nunca aposte mais do que pode perder. Se você ou alguém que conhece apresenta sinais de comportamento problemático com jogos, procure ajuda profissional.
