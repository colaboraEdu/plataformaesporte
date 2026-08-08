# 🚀 BetVision AI — Plano de Produção (Go-To-Production)

**Versão**: 1.0 | **Data**: 4 de Agosto de 2026 | **Autor**: Equipe BetVision

---

## 1. Diagnóstico Atual

### 1.1 O que já está funcionando (Real)

| Componente | Status | Evidência |
|---|---|---|
| Plataforma completa (31 páginas) | ✅ Funcional | Todos HTTP 200 |
| Backend (19 routers, 18 serviços) | ✅ Funcional | 66 testes passando |
| Modelos ML (6 modelos) | ✅ Funcional | Poisson, Elo, XGBoost, LightGBM, CatBoost, Ensemble |
| Motor de Oportunidades | ✅ Funcional | EV, Score, Ranking |
| Autenticação JWT/MFA/RBAC | ✅ Funcional | Security Whitepaper |
| Infraestrutura (Docker, K8s, Terraform) | ✅ Pronto | `infra/` completo |
| Observabilidade | ✅ Funcional | Prometheus `/metrics` |
| Documentação (24 docs) | ✅ Completa | `docs/` |

### 1.2 O que está SIMULADO (precisa virar real)

| Componente | Simulado → Real | Impacto |
|---|---|---|
| **Dados de partidas** | Seed manual → API real | CRÍTICO — sem dados reais não há análise real |
| **Odds** | 5.320 snapshots simulados → Odds API | CRÍTICO — coração do produto |
| **Estatísticas** | Geradas → API-Football | ALTO — xG, forma, desfalques |
| **Pagamentos** | Stub → Stripe | ALTO — monetização |
| **Emails** | Console → SMTP real | MÉDIO — verificação, senha, alertas |
| **Hermes Agent** | Regras → OpenAI API | MÉDIO — conversa natural |
| **Cloudflare/Sentry** | Stub → Real | BAIXO — observabilidade |

---

## 2. Arquitetura de Produção

```
┌─────────────────────────────────────────────────────────────────────┐
│                          DNS (Route 53)                             │
│                    betvision.ai  |  api.betvision.ai                │
└──────────────────────────┬──────────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    CDN (CloudFront) — 31 páginas estáticas          │
├─────────────────────────────────────────────────────────────────────┤
│                ALB (Application Load Balancer)                      │
├─────────────────────────────────────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐               │
│  │ Frontend │ │ Backend  │ │ Celery   │ │ Celery   │               │
│  │ (2 pods) │ │ (3 pods) │ │ Workers  │ │  Beat    │               │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘               │
├─────────────────────────────────────────────────────────────────────┤
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐       │
│  │PostgreSQL│ │  Redis   │ │ClickHouse│ │ ML (ONNX)        │       │
│  │ (RDS)    │ │(ElastiCas)│ │ (analytics)│ (separado)      │       │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────────┘       │
├─────────────────────────────────────────────────────────────────────┤
│              INTEGRAÇÕES EXTERNAS (6 APIs GRATUITAS)                 │
│  football-data.org │ The Odds API │ football-data.co.uk            │
│  StatsBomb │ TheSportsDB │ OpenLigaDB │ Stripe │ SendGrid │ OpenAI │
└─────────────────────────────────────────────────────────────────────┘
```

> **📌 ATUALIZAÇÃO (04/08/2026)**: API-Football **substituída** por 6 APIs gratuitas em rotação.
> Detalhes em [PESQUISA_APIS_GRATUITAS.md](./PESQUISA_APIS_GRATUITAS.md).
> **Economia**: $50/mês (100% do custo de dados eliminado).

---

## 3. Faseamento (12 semanas)

### 🟢 FASE A — Fundação de Produção (Semanas 1-2)

**Objetivo**: Ambiente de produção real hospedado.

| # | Tarefa | Entregável | Critério de Aceite |
|---|---|---|---|
| A1 | Criar contas AWS (ou Railway/Render) | Contas configuradas | Acesso admin |
| A2 | Aplicar Terraform | Infra provisionada | `terraform apply` sem erro |
| A3 | Configurar domínio + SSL | betvision.ai ativo | HTTPS funcional |
| A4 | Deploy inicial Docker | Stack rodando em prod | Health check OK |
| A5 | CI/CD para staging | Pipeline automático | Push → deploy staging |

**Investimento**: ~$100/mês (t3.medium + db.t3.medium + Redis)

### 🟢 FASE B — Dados Reais com 6 APIs Gratuitas em Rotação (Semanas 3-5)

**Objetivo**: Substituir dados simulados por dados reais usando 6 APIs gratuitas com failover.

| # | Tarefa | Entregável | Critério de Aceite |
|---|---|---|---|
| B1 | Criar contas gratuitas (football-data.org, The Odds API, TheSportsDB, OpenLigaDB) | 4 API keys | Acesso confirmado |
| B2 | Implementar `ingestion/provider_manager.py` (orquestrador + circuit breaker) | Camada de abstração | Rotação automática |
| B3 | Integrar The Odds API (primária) + Bzzoiro (fallback) para odds | Odds reais | 20+ ligas |
| B4 | Integrar football-data.org para partidas | Ingestão de partidas | Partidas reais diárias |
| B5 | Integrar TheSportsDB para logos/elencos | Metadata | Escudos reais |
| B6 | Integrar football-data.co.uk + StatsBomb para histórico | Dataset 5 temporadas | 20K+ partidas |
| B7 | Cache Redis 5 min + Celery schedule | 4.300+ calls/dia úteis | Quota suficiente |
| B8 | Testar failover: derrubar primária → fallback assume | Resiliente | Zero downtime |

**Custo dados**: **$0/mês** (eram $50-80) — veja [PESQUISA_APIS_GRATUITAS.md](./PESQUISA_APIS_GRATUITAS.md)

### 🟢 FASE C — Monetização (Semanas 6-7)

**Objetivo**: Processar pagamentos reais.

| # | Tarefa | Entregável | Critério de Aceite |
|---|---|---|---|
| C1 | Conta Stripe (ou Mercado Pago) | Conta verificada | Test mode OK |
| C2 | Implementar `payments/stripe.py` | Checkout real | Pagamento de teste OK |
| C3 | Webhooks Stripe | Atualização de assinatura | Renovação automática |
| C4 | Faturas + emails | Billing completo | Invoice enviado |
| C5 | Período de teste 7 dias | Trial automático | Trial → premium |

**Custo**: Taxa Stripe ~2.9% + R$0,50/transação

### 🟢 FASE D — Comunicação (Semanas 7-8)

**Objetivo**: Emails e notificações reais.

| # | Tarefa | Entregável | Critério de Aceite |
|---|---|---|---|
| D1 | SendGrid (plano free 100 emails/dia) | SMTP configurado | Email de boas-vindas recebido |
| D2 | Verificação de email | Fluxo real | Link verificado |
| D3 | Recuperação de senha real | Reset funcional | Senha alterada |
| D4 | Alertas por email | Notificações reais | Alertas entregues |
| D5 | Push notifications (Web Push) | Notificações browser | Push recebido |

**Custo**: $0 (SendGrid free tier)

### 🟢 FASE E — Hermes Agent Real (Semanas 8-9)

**Objetivo**: IA conversacional real.

| # | Tarefa | Entregável | Critério de Aceite |
|---|---|---|---|
| E1 | Conta OpenAI | API key | Teste de chat |
| E2 | LangChain + function calling | Agente real | Respostas contextuais |
| E3 | RAG sobre dados da plataforma | Retrieval | Cita fontes reais |
| E4 | Safety constraints | Guardrails | Sem promessas de lucro |
| E5 | Custo por conversa monitorado | Budget control | < $0.01/conversa |

**Custo**: ~$5-20/mês (gpt-4o-mini)

### 🟢 FASE F — Modelos Treinados (Semanas 9-11)

**Objetivo**: Modelos ML com dados históricos reais.

| # | Tarefa | Entregável | Critério de Aceite |
|---|---|---|---|
| F1 | Coletar 5 temporadas históricas | Dataset real | 20K+ partidas |
| F2 | Treinar Poisson/Dixon-Coles | Modelo calibrado | Brier < 0.22 |
| F3 | Treinar XGBoost | Modelo otimizado | AUC > 0.65 |
| F4 | Ensemble com stacking | Modelo combinado | +2% vs melhor individual |
| F5 | Backtest real dos modelos | Relatório | Sharpe > 0.5 |
| F6 | MLflow + Champion/Challenger | MLOps ativo | Shadow deploy |

### 🟢 FASE G — Hardening (Semana 12)

**Objetivo**: Segurança e escala.

| # | Tarefa | Entregável | Critério de Aceite |
|---|---|---|---|
| G1 | Pen test (OWASP ZAP) | Relatório | Sem críticos |
| G2 | Rate limiting Redis | Distribuído | 100 req/min |
| G3 | Backups automáticos | RPO < 1h | Restore testado |
| G4 | Load test (k6) | Relatório | 100 users OK |
| G5 | Sentry real | Error tracking | Alertas ativos |
| G6 | Docs de produção atualizadas | Runbook vivo | Time consegue operar |

---

## 4. Orçamento Mensal (Produção) — ATUALIZADO

| Item | Custo/mês |
|---|---|
| AWS (EC2 + RDS + Redis + S3) | $100-150 |
| ~~The Odds API~~ | ~~$20~~ → **$0** (free tier 500 req/mês + cache) |
| ~~API-Football~~ | ~~$30~~ → **$0** (substituída por 6 APIs grátis) |
| Stripe (taxas) | ~3% das vendas |
| SendGrid | $0 (free tier) |
| OpenAI | $5-20 |
| Sentry | $0 (free tier) |
| Domínio + SSL | $15/ano |
| **Total estimado** | **~$150-200/mês** (era $200-250) |

### Receita Necessária para Break-even
- Premium R$49,90/mês → **~20 assinantes** (era 25)

### 💰 Economia com 6 APIs Gratuitas
```
API-Football  $30/mês  →  $0  (football-data.org + OpenLigaDB + TheSportsDB)
The Odds API  $20/mês  →  $0  (free tier + cache + Bzzoiro fallback)
Histórico     $0       →  $0  (football-data.co.uk CSV + StatsBomb)
─────────────────────────────────────────────
Economia total: $50/mês = 100% do custo de dados eliminado
```

---

## 5. Riscos e Mitigação

| Risco | Probabilidade | Impacto | Mitigação |
|---|---|---|---|
| API de dados indisponível | Baixa | Alto | Fallback multi-provider (circuit breaker) |
| Custos crescentes | Média | Médio | Budget alerts, cache agressivo |
| Qualidade dos modelos | Média | Alto | Shadow deploy, threshold mínimo de Score |
| Compliance apostas | Alta | Crítico | Avisos legais, sem operação de casa |
| Churn assinantes | Média | Alto | Onboarding, alertas de valor real |

---

## 6. Equipe Recomendada

| Papel | Full-time | Part-time |
|---|---|---|
| Backend (Python/FastAPI) | 1 | 1 |
| Frontend (Next.js) | 1 | — |
| DevOps/Infra | — | 1 |
| Data/ML | — | 1 |
| Product/QA | — | 1 |
| **Total** | **2 FT + 4 PT** | |

---

## 7. Próximos 30 Dias (Primeiros Passos Concretos)

### Semana 1 — Começar Agora
- [ ] Criar contas gratuitas (SEM cartão):
  - [ ] football-data.org → `www.football-data.org/register`
  - [ ] The Odds API → `the-odds-api.com`
  - [ ] TheSportsDB → `thesportsdb.com` (Patreon free tier)
  - [ ] OpenLigaDB → `openligadb.de` (sem auth)
- [ ] Baixar 3 temporadas históricas → `football-data.co.uk` (CSV)
- [ ] Implementar `backend/app/services/provider_manager.py` (orquestrador 6 APIs)
- [ ] Configurar `.env.production` com as 4+ API keys

### Semana 2
- [ ] Integrar football-data.org (partidas) + The Odds API (odds)
- [ ] Implementar cache Redis 5 min (estica quota 10-20x)
- [ ] Circuit breaker com failover automático entre as 6 APIs
- [ ] Cron Celery: `*/5 * * * *` (odds) + `0 0 * * *` (matches)

### Semana 3
- [ ] Treinar modelos com dados históricos reais (football-data.co.uk)
- [ ] Stripe test mode integrado
- [ ] SendGrid SMTP real
- [ ] Deploy para Railway (simples) ou AWS (completo)

---

## 8. Métricas de Sucesso (KPIs)

| KPI | Meta (90 dias) |
|---|---|
| Usuários registrados | 500 |
| Assinantes premium | 50 (10%) |
| Partidas diárias com dados | 100% das 20 ligas |
| Odds atualizadas | < 5 min de atraso |
| Precisão dos modelos (Brier) | < 0.25 |
| Disponibilidade | 99.9% |
| Tempo de resposta API | p95 < 500ms |
| NPS | > 40 |

---

## 9. Decisão: Fazer vs Terceirizar

| Item | Recomendação | Por quê |
|---|---|---|
| **Hosting** | Railway/Render (início) → AWS (escala) | Menos ops no início |
| **Dados esportivos** | 6 APIs gratuitas em rotação (football-data.org, The Odds API, TheSportsDB, OpenLigaDB, football-data.co.uk, StatsBomb) | $0/mês, failover, quota suficiente com cache |
| **Pagamentos** | Stripe | Best-in-class, docs excelentes |
| **IA** | OpenAI API | Custo-benefício |
| **Monitoramento** | Sentry + Prometheus | Free tiers generosos |
| **Emails** | SendGrid | Free 100/dia, escalável |

---

*Documento vivo — atualizado a cada decisão de arquitetura. Próxima revisão: após Fase B.*
