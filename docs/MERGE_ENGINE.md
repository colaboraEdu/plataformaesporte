# 🧬 Merge Engine — Arquitetura de Compilação Multi-API

**Data**: 4 de Agosto de 2026
**Decisão**: Compilado (merge de todas as fontes) com fallback implícito — SUPERIOR ao rodízio puro.

---

## 1. Por que Compilado > Rodízio

| Critério | Rodízio | Compilado ✅ |
|---|---|---|
| Cobertura de ligas | 1 fonte por vez | **Soma de todas** (API-Football 800+ + football-data 12 + OpenLigaDB) |
| Bookmakers | 1 fonte de odds | **Soma** (The Odds API 40+ + Bzzoiro 17+ + football-data.co.uk históricos) |
| Estatísticas | 1 fonte | **xG (StatsBomb) + forma (football-data) + lesões (API-Football)** |
| Metadata | 1 fonte | **Logos (TheSportsDB) + elencos (API-Football) + escudos** |
| Resiliência | Circuit breaker manual | **Failover implícito** — 5 fontes cobrem se 1 cair |
| Qualidade | Depende da fonte ativa | **Melhor dado de cada fonte por campo** |

---

## 2. Fontes e Confiança por Domínio

| Fonte | Partidas | Odds | Estatísticas | xG | Elencos | Logos | Confiança |
|---|---|---|---|---|---|---|---|
| **API-Football** (gratuito 100/dia) | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ (pago) | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ | 0.90 |
| **football-data.org** (10/min) | ⭐⭐⭐⭐ | ❌ | ⭐⭐⭐ | ❌ | ⭐⭐⭐ | ❌ | 0.85 |
| **TheSportsDB** (~100/100s) | ⭐⭐ | ❌ | ⭐⭐ | ❌ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 0.70 |
| **StatsBomb** (ilimitado) | ❌ | ❌ | ⭐⭐⭐⭐⭐ (eventos) | ⭐⭐⭐⭐⭐ | ❌ | ❌ | 0.95 |
| **football-data.co.uk** (CSV) | ⭐⭐⭐ (histórico) | ⭐⭐⭐⭐⭐ (histórico) | ⭐⭐ | ❌ | ❌ | ❌ | 0.90 |
| **OpenLigaDB** (ilimitado) | ⭐⭐⭐ (Alemão) | ❌ | ⭐⭐ | ❌ | ⭐ | ❌ | 0.75 |

---

## 3. Fluxo do Merge Engine

```
┌─────────────────────────────────────────────────────────────────────┐
│                    ORCHESTRATOR (provider_manager.py)               │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  1. FAN-OUT: dispara todas as fontes em PARALELO                    │
│     ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐           │
│     │ API-Foot │ │football  │ │SportsDB  │ │StatsBomb │           │
│     │ ball     │ │-data.org │ │          │ │(histórico)│           │
│     └──────────┘ └──────────┘ └──────────┘ └──────────┘           │
│                                                                     │
│  2. NORMALIZAÇÃO: cada fonte → schema comum                         │
│     { source, source_id, team_home, team_away, kickoff, ... }      │
│                                                                     │
│  3. ENTITY RESOLUTION (dedup):                                      │
│     "Flamengo" (API-Football) == "Flamengo RJ" (football-data)      │
│     → fuzzy match + alias table + ELOR team IDs                     │
│                                                                     │
│  4. MERGE POR CAMPO (melhor fonte vence por campo):                 │
│     odds:    The Odds API > Bzzoiro                                │
│     xG:      StatsBomb > API-Football                               │
│     logos:   TheSportsDB > API-Football                             │
│     lesões:  API-Football > (fallback)                              │
│                                                                     │
│  5. SCORE DE CONFIANÇA: quality_score por registro                  │
│     = média ponderada das fontes que confirmaram o dado             │
│                                                                     │
│  6. PERSISTÊNCIA: PostgreSQL (dados atuais) + ClickHouse (histórico)│
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 4. Entity Resolution (O Desafio Central)

O mesmo time tem nomes diferentes em cada fonte:

| Fonte | Nome do Time |
|---|---|
| API-Football | `Flamengo` |
| football-data.org | `Flamengo RJ` |
| TheSportsDB | `Flamengo (BRA)` |

### Solução em 3 camadas:

```
1. ALIAS TABLE (PostgreSQL)
   team_aliases: { canonical_team_id, source, source_team_name }

2. FUZZY MATCH (só para casos novos)
   Levenshtein distance > 0.85 + mesmo país + mesmo campeonato

3. MATCH BY EXTERNAL ID (quando a fonte fornece)
   API-Football id: 130 | football-data id: 16 | TheSportsDB id: 12345
```

---

## 5. Merge por Campo (Qual Campo Ganha)

```python
FIELD_PRIORITY = {
    # campo: [fonte_1 (melhor), fonte_2, fonte_3]
    "odds":      ["the_odds_api", "bzzoiro", "api_football"],
    "xg":        ["statsbomb", "api_football"],
    "xga":       ["statsbomb", "api_football"],
    "lineups":   ["api_football", "football_data"],
    "injuries":  ["api_football"],
    "form":      ["football_data", "api_football"],
    "standings": ["football_data", "api_football", "openligadb"],
    "logos":     ["thesportsdb", "api_football"],
    "squads":    ["thesportsdb", "api_football"],
    "referee":   ["api_football", "football_data"],
    "weather":   ["api_football", "openligadb"],
    "historical_odds": ["football_data_co_uk", "statsbomb"],
}
```

---

## 6. Score de Confiança (Data Quality)

```python
def confidence_score(sources_agreeing: int, total_sources: int,
                     source_quality: dict) -> float:
    """Score 0-1 indicando confiabilidade do registro compilado."""
    # Cada fonte tem peso de qualidade
    weights = {s: q for s, q in source_quality.items() if s in sources_used}
    total_weight = sum(weights.values())
    # Fontes que concordam com o valor vencedor
    agreement = sum(w for s, w in weights.items() if s in sources_agreeing)
    return agreement / total_weight if total_weight > 0 else 0.5
```

**Regra**: se `confidence_score < 0.60` → marca registro como `LOW_CONFIDENCE`
(conforme §34 da spec: não gerar recomendação premium com dados ruins)

---

## 7. Estratégia de Quota (Como Sobreviver aos Limits)

| Fonte | Limite | Uso com cache 5min |
|---|---|---|
| **API-Football** | 100 req/dia | 20 ligas × 2 mercados × 2 calls = **80/dia** (sem cache é apertado; com cache 30min = folga) |
| **football-data.org** | 10 req/min | 14.400/dia — **folga enorme** |
| **TheSportsDB** | ~100/100s | Logos/elencos: 1 call por time por dia = **~50/dia** |
| **The Odds API** | 500 req/mês | 20 ligas × 3 mercados × 30 dias = **1.800 → cache 5min reduz para ~300/mês** ✅ |

> **Importante**: API-Football no plano gratuito (100 req/dia) precisa ser usado com **muita parcimônia** — apenas para dados que nenhuma outra fonte fornece (lesões, escalações, arbitragem). O resto vem das fontes com limites generosos.

---

## 8. Implementação (provider_manager.py)

```python
class ProviderManager:
    """Orquestra múltiplos provedores e compila os dados."""

    PROVIDERS = {
        "api_football":     APIFootballClient(priority=1),
        "football_data":    FootballDataClient(priority=2),
        "thesportsdb":      TheSportsDBClient(priority=3),
        "the_odds_api":     TheOddsAPIClient(priority=4),
        "openligadb":       OpenLigaDBClient(priority=5),
        "statsbomb":        StatsBombClient(priority=6),  # histórico
    }

    async def fetch_match(self, match_ref) -> CompiledMatch:
        """Busca em TODAS as fontes e compila."""
        results = await asyncio.gather(*[
            provider.get_match(match_ref)
            for provider in self.PROVIDERS.values()
        ], return_exceptions=True)

        # Normaliza + resolve entidades + merge por campo
        compiled = self._merge(results)
        return compiled

    async def fetch_odds(self, match_id) -> CompiledOdds:
        """Soma odds de todas as fontes de odds."""
        # The Odds API + Bzzoiro + API-Football
        # → maior cobertura de bookmakers, melhor odd por seleção
```

---

## 9. Vantagens Finais do Compilado

1. ✅ **Odds mais completas**: bookmakers de 3+ fontes somadas
2. ✅ **Melhor cobertura**: 800+ ligas (API-Football) + 12 (football-data) + alemãs (OpenLigaDB)
3. ✅ **Maior qualidade**: xG do StatsBomb (melhor do mundo) + lesões do API-Football
4. ✅ **Resiliência nativa**: se qualquer fonte cair, as outras 5 continuam
5. ✅ **Score de confiança** documentado (§34 spec)
6. ✅ **Sem custo**: 6 APIs gratuitas
7. ✅ **Backtesting rico**: football-data.co.uk (30 anos) + StatsBomb (eventos)

---

## 10. Riscos do Compilado

| Risco | Mitigação |
|---|---|
| Deduplicação incorreta | Alias table + fuzzy match + revisão manual inicial |
| Merge de odds divergentes | Usar melhor odd por seleção + registrar origem |
| API-Football quota apertada | Cache 30min + prioridade para dados exclusivos |
| Dados conflitantes entre fontes | Campo `source_priority` + score de confiança |
