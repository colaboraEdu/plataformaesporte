# 📡 Pesquisa — 6 Melhores APIs Gratuitas de Futebol (Substituindo API-Football)

**Data**: 4 de Agosto de 2026
**Objetivo**: Eliminar custo de API-Football ($30/mês) usando até 6 APIs gratuitas em rotação.

---

## 🏆 Ranking das 6 Melhores APIs Gratuitas

### 1. football-data.org — Melhor Geral (Matches + Competições)
| Atributo | Valor |
|---|---|
| **Custo** | $0 (grátis, sem cartão) |
| **Limites** | 10 req/min (registrado grátis), 100 req/dia (anônimo) |
| **Cobertura** | 12 competições (Big 5 europeias + Champions + Copa do Mundo) |
| **Dados** | Partidas, resultados, classificações, escalações (básicas) |
| **Formatos** | JSON, REST |
| **Uso na plataforma** | ✅ Catálogo de partidas e competições |
| **Limitação** | Sem xG, sem dados ao vivo no free tier, sem odds |
| **Site** | [football-data.org](https://www.football-data.org) |

### 2. The Odds API — Melhor para Odds (Substitui parte do API-Football)
| Atributo | Valor |
|---|---|
| **Custo** | $0 (Starter: 500 req/mês) |
| **Cobertura** | 40+ bookmakers, 30+ esportes |
| **Dados** | Odds 1X2 (moneyline), spreads, totals, player props |
| **Uso na plataforma** | ✅ Comparador de odds, EV, oportunidades |
| **Limitação** | 500 req/mês ≈ 16/dia — precisa cache agressivo (5 min) |
| **Site** | [the-odds-api.com](https://the-odds-api.com) |

### 3. football-data.co.uk — Melhor para Backtesting (Substitui dados históricos)
| Atributo | Valor |
|---|---|
| **Custo** | $0 (downloads CSV gratuitos) |
| **Cobertura** | 25+ ligas, 30+ anos de histórico |
| **Dados** | Resultados, odds de dezenas de bookmakers (Bet365, Pinnacle...) |
| **Uso na plataforma** | ✅ Backtesting de estratégias, treinamento de modelos |
| **Limitação** | Sem API REST ao vivo — CSV/download |
| **Site** | [football-data.co.uk](https://www.football-data.co.uk) |

### 4. StatsBomb Open Data — Melhor para Analytics (xG)
| Atributo | Valor |
|---|---|
| **Custo** | $0 (100% grátis, sem API key, sem rate limit) |
| **Cobertura** | 3.400+ eventos por partida, xG, freeze frames, 360 tracking |
| **Dados** | Event-level: passes, finalizações, xG, xA |
| **Uso na plataforma** | ✅ Modelos Expected Goals, análise avançada |
| **Limitação** | Histórico apenas (FA WSL, Copa Feminina 2023, CL/Liga selecionadas) |
| **Pacote Python** | `statsbombpy` |
| **Site** | [github.com/statsbomb/open-data](https://github.com/statsbomb/open-data) |

### 5. TheSportsDB — Melhor para Metadata (Logos, Times, Elencos)
| Atributo | Valor |
|---|---|
| **Custo** | $0 (via Patreon tier gratuito) |
| **Limites** | ~100 req/100s |
| **Cobertura** | Multi-esporte (futebol, basquete, baseball), 1.000+ equipes |
| **Dados** | Logos, badges, jogadores, elencos, próximos jogos |
| **Uso na plataforma** | ✅ Escudos, fotos de jogadores, elencos |
| **Limitação** | Profundidade estatística baixa |
| **Site** | [thesportsdb.com](https://www.thesportsdb.com) |

### 6. OpenLigaDB — Melhor Fallback Zero-Friction
| Atributo | Valor |
|---|---|
| **Custo** | $0 (100% grátis, SEM autenticação) |
| **Limites** | Sem rate limit publicado |
| **Cobertura** | Bundesliga e ligas alemãs |
| **Dados** | Partidas, resultados, equipes |
| **Uso na plataforma** | ✅ Fallback para ligas alemãs |
| **Limitação** | Apenas ligas alemãs |
| **Site** | [openligadb.de](https://www.openligadb.de) |

### 🎁 Bônus (Alternativas)

| API | Custo | Por que considerar |
|---|---|---|
| **Bzzoiro Sports Data (BSD)** | $0 | Odds de 17+ bookmakers GRÁTIS, escalações, lesões, xG, 65+ ligas (novo/indie — validar confiabilidade) |
| **Highlightly** | $0 (100 req/dia) | 950+ ligas, odds de 75-100+ bookmakers, destaques |
| **ESPN API (não oficial)** | $0 (ilimitado) | Placar ao vivo, sem odds — bom fallback |
| **Zafronix** | $0 (250 req/dia) | 28 APIs, incluindo Copa do Mundo 2026 |

---

## 🌀 Estratégia FINAL: Compilado (Merge) — Não Rodízio

> **📌 DECISÃO (04/08/2026)**: O sistema **puxa dados de TODAS as fontes simultaneamente** e entrega um **compilado** — não faz rodízio (1 por vez).
> Detalhes técnicos em [MERGE_ENGINE.md](./MERGE_ENGINE.md).

### Por que Compilado > Rodízio
1. ✅ **Soma de cobertura**: 800+ ligas (API-Football) + 12 (football-data) + alemãs (OpenLigaDB)
2. ✅ **Soma de bookmakers**: odds de The Odds API + Bzzoiro + históricos
3. ✅ **Melhor dado por campo**: xG (StatsBomb) + lesões (API-Football) + logos (TheSportsDB)
4. ✅ **Failover implícito**: se 1 fonte cai, as outras 5 cobrem
5. ✅ **Score de confiança** por registro (§34 spec)

### Arquitetura
```
FAN-OUT PARALELO → NORMALIZA → ENTITY RESOLUTION (dedup) → MERGE POR CAMPO → COMPILADO
```

### Fontes Incluídas (8 no total)

| Fonte | Custo | Papel no Compilado |
|---|---|---|
| **API-Football** (plano GRATUITO) | $0 (100 req/dia) | Lesões, escalações, arbitragem, 800+ ligas |
| **football-data.org** | $0 (10 req/min) | Partidas, classificações, forma |
| **TheSportsDB** | $0 (~100 req/100s) | Logos, elencos, fotos |
| **The Odds API** | $0 (500 req/mês) | Odds 40+ bookmakers |
| **StatsBomb** | $0 (ilimitado) | xG, eventos (histórico) |
| **football-data.co.uk** | $0 (CSV) | 30 anos histórico + odds backtest |
| **OpenLigaDB** | $0 (ilimitado) | Fallback ligas alemãs |
| **Bzzoiro (BSD)** | $0 | Odds grátis 17+ bookmakers (validar) |

### Gestão de Quota (API-Football 100/dia é o limitante)
| Dado | Fonte primária | API-Football usa? |
|---|---|---|
| Partidas | football-data.org | ❌ (economiza quota) |
| Odds | The Odds API | ❌ |
| Logos/elencos | TheSportsDB | ❌ |
| xG | StatsBomb | ❌ |
| Lesões/escalações | API-Football | ✅ (única fonte) |
| Arbitragem | API-Football | ✅ (única fonte) |

→ **API-Football reservada apenas para dados EXCLUSIVOS** (lesões, escalações, arbitragem) ≈ 50-80 calls/dia com cache.

---

## 🌀 Arquitetura de Rotação Multi-API (6 APIs Simultâneas) — SUPERADA

### Estratégia: Capacidade por Domínio + Failover

```
                    ┌─────────────────────────────┐
                    │     PROVEDOR ORCHESTRATOR   │
                    │  (abstraction layer)        │
                    └──────────┬──────────────────┘
                               │
      ┌──────────┬─────────────┼─────────────┬──────────────┐
      ▼          ▼             ▼             ▼              ▼
┌─────────┐ ┌─────────┐ ┌─────────┐ ┌──────────┐ ┌────────────┐
│ODDS     │ │MATCHES │ │HISTÓRICO│ │ANALYTICS │ │METADATA    │
│The Odds │ │football │ │football │ │StatsBomb │ │TheSportsDB │
│API      │ │-data.org│ │-data.co │ │(xG)      │ │(logos/esc) │
│+BSD     │ │+OpenLiga│ │.uk      │ │          │ │            │
└─────────┘ └─────────┘ └─────────┘ └──────────┘ └────────────┘
     │            │           │           │            │
     ▼            ▼           ▼           ▼            ▼
┌──────────────────────────────────────────────────────────────┐
│                    REDIS CACHE (5 min TTL)                   │
│        = Estica os rate limits em 10-20x                    │
└──────────────────────────────────────────────────────────────┘
```

### Como Funciona o Rodízio

1. **Prioridade por domínio**:
   - **Odds**: The Odds API (primária) → Bzzoiro (fallback) → Highlightly (terceira)
   - **Partidas**: football-data.org (primária) → OpenLigaDB (fallback)
   - **Histórico/Backtest**: football-data.co.uk (CSV) → StatsBomb (eventos)
   - **Metadata**: TheSportsDB

2. **Circuit Breaker** (já implementado em `core/resilience.py`):
   - 3 falhas consecutivas → desliga provedor por 30s
   - 5 falhas → 120s
   - Health check automático para reativar

3. **Cache em camadas** (multiplica limite):
   - Odds: cache 5 min → 500 req/mês viram ~4.300/mês úteis
   - Partidas: cache 30 min → 10 req/min suficientes
   - Metadata: cache 24h (logos não mudam)

4. **Cálculo de capacidade** (com cache de 5 min):
   | API | Limite | Calls/dia úteis | Cobre |
   |---|---|---|---|
   | The Odds API | 500/mês | ~4.300 (com cache) | 20 ligas × 3 mercados |
   | football-data.org | 10/min | 14.400 | Todas as partidas |
   | TheSportsDB | 100/100s | ~40.000 | Logos + elencos |
   | OpenLigaDB | ilimitado | ilimitado | Bundesliga |
   | football-data.co.uk | ilimitado | ilimitado | Histórico backtest |
   | StatsBomb | ilimitado | ilimitado | xG analytics |

### Quota Total: ~58.700+ chamadas/dia úteis — GRATUITO
*(vs 100 req/dia do API-Football pago)*

---

## 💰 Economia vs Plano Original

| Item | Plano Original | Novo Plano | Economia |
|---|---|---|---|
| API-Football | $30/mês | $0 | **$30/mês** |
| The Odds API | $20/mês | $0 (free tier) | **$20/mês** |
| **Total dados** | **$50/mês** | **$0/mês** | **$50/mês (100%)** |

**Novo orçamento mensal total**: ~$150-200/mês (apenas AWS + OpenAI + Stripe)
**Break-even**: ~20 assinantes (era 25)

---

## 📋 Validações Pendentes (Antes de Codar)

- [ ] Criar contas em: football-data.org, The Odds API, TheSportsDB (grátis)
- [ ] Testar Bzzoiro (BSD) — validar confiabilidade (serviço novo)
- [ ] Baixar 3 temporadas de football-data.co.uk para backtest
- [ ] Verificar se StatsBomb tem as ligas necessárias
- [ ] Testar rate limits reais de cada API

---

## Fonte da Pesquisa

- [football-data.org](https://www.football-data.org)
- [The Odds API](https://the-odds-api.com)
- [football-data.co.uk](https://www.football-data.co.uk)
- [StatsBomb Open Data](https://github.com/statsbomb/open-data)
- [TheSportsDB](https://www.thesportsdb.com)
- [OpenLigaDB](https://www.openligadb.de)
- [Bzzoiro Sports Data](https://sports.bzzoiro.com)
- [Highlightly](https://highlightly.com)
- [Zafronix](https://zafronix.com)
