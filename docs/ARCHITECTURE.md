# Arquitetura do Sistema: BetVision AI

Este documento detalha a arquitetura técnica da Plataforma Esporte (BetVision AI), focada em análise estatística avançada, probabilidades e cálculos baseados em inteligência artificial.

## Visão Geral

A plataforma foi construída sob um modelo **Cliente-Servidor (SaaS Multi-tenant)**, em que o front-end consome serviços e dados através de uma API RESTful do back-end. A lógica central de análise (modelos estatísticos de Machine Learning e Inteligência Artificial) reside no backend.

## Camadas da Arquitetura

### 1. Frontend (Next.js + React)
- **Framework Core**: Next.js 14, proporcionando SSR (Server-Side Rendering) e CSR.
- **Linguagem**: TypeScript para segurança de tipagem e manutenibilidade.
- **Estilização**: Tailwind CSS com componentes baseados em `shadcn/ui`.
- **Responsabilidade**: Renderização do dashboard, widgets, interface de login e telas ricas em visualização de dados esportivos.

### 2. Backend (FastAPI + Python)
- **Framework Core**: FastAPI, garantindo altíssima performance para as APIs REST graças à sua assincronicidade (ASGI) e tipagem Pydantic.
- **ORM e Database**: SQLAlchemy 2.0 integrado com PostgreSQL.
- **Filas e Assincronismo**: Celery com Redis para executar tarefas de longa duração em background (ex: cálculos pesados de backtesting, atualizações de odds em tempo real).
- **Estrutura Modular**: As regras de negócio são divididas em serviços específicos (camada `app/services`), enquanto os end-points ficam em `app/api/v1`.

### 3. Inteligência Artificial e Modelos Estatísticos
- **Machine Learning**: Modelos de Regressão Logística, Poisson e Elo Rating gerados utilizando `scikit-learn`, `XGBoost` e `LightGBM`.
- **Governança de ML (MLOps)**: Uso do `MLflow` para controle de versões de modelos de previsão e experimentação.
- **Agentes (LLM)**: Integração via LangChain com OpenAI (Hermes Agent) para consultas contextuais do usuário sobre os dados e estratégias.

### 4. Infraestrutura e DevSecOps
- **Banco de Dados**: PostgreSQL 16 (Armazenamento relacional de times, partidas, mercados e estratégias).
- **Conteinerização**: Docker e Docker Compose nativos para orquestração local de múltiplos serviços (Backend, Frontend, Redis, Postgres e Celery Workers).
- **Deployment**: Preparado para Kubernetes.
- **CI/CD**: Workflows automatizados via GitHub Actions `.github`.

## Padrões de Segurança (Global Guidelines)
1. **Infraestrutura Defensiva**: Imagens Multi-stage no Docker; Restrição de portas.
2. **Autenticação Segura**: Controle de acesso por JWT / integração nativa (RBAC multi-tenant).
3. **Cálculo Desacoplado**: O front-end nunca calcula métricas sensíveis, recebendo do back-end apenas os resultados de EV e Probabilidade limpos.

## Diagrama de Interações Básico

```text
[ Usuário / Navegador ] 
       │
 (HTTP/REST) 
       ▼
[ Frontend Next.js ] ─── (API Requests) ───▶ [ Backend FastAPI ]
                                                    │
                                                    ├──▶ [ PostgreSQL 16 ] (Dados persistentes)
                                                    ├──▶ [ Redis ] (Cache & Message Broker)
                                                    │        ▼
                                                    │   [ Celery Workers ] (Tarefas Assíncronas)
                                                    │
                                                    └──▶ [ MLflow / Modelos ML ] (Inferencia)
```
