"""Hermes Agent — AI-powered sports analysis assistant."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_auth
from app.services.opportunity_service import OpportunityEngine
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/hermes", tags=["Hermes Agent"])


def build_context(matches_data: list, opportunities_data: list) -> str:
    """Build context string from live data for Hermes Agent."""
    ctx = "=== PARTIDAS DISPONÍVEIS ===\n"
    for m in matches_data[:10]:
        ctx += f"- {m['home_team']} vs {m['away_team']} ({m['competition']}) em {m['kickoff_time'][:16]}\n"

    ctx += "\n=== MELHORES OPORTUNIDADES ===\n"
    for o in opportunities_data[:10]:
        ctx += (
            f"#{o['rank']} Score:{o['betvision_score']} | {o['home_team']} vs {o['away_team']} | "
            f"Mercado: {o['market']} | Seleção: {o['selection']} | "
            f"Odd: {o['best_odd']} | EV: {o['expected_value_pct']:+.1f}% | "
            f"Prob: {o['model_probability']:.0%} | Risco: {o['risk_level']}\n"
        )

    return ctx


def answer_query(question: str, context: str) -> str:
    """Generate a response from Hermes Agent using rule-based NLP for MVP.

    In production, this would use LangChain + OpenAI function calling.
    For MVP, we use keyword-based matching with real data context.
    """
    q = question.lower().strip()

    # Parse opportunities from context
    import re

    opp_lines = []
    in_opps = False
    for line in context.split("\n"):
        if "MELHORES OPORTUNIDADES" in line:
            in_opps = True
            continue
        if in_opps and line.startswith("#"):
            opp_lines.append(line)
        elif in_opps and not line.startswith("#") and line.strip():
            in_opps = False

    # Greetings
    if any(w in q for w in ["olá", "oi", "hey", "bom dia", "boa tarde", "boa noite"]):
        return (
            "👋 Olá! Sou o Hermes, assistente de inteligência esportiva da BetVision AI. "
            "Posso ajudar com análises de jogos, oportunidades de valor, comparações entre times e explicações de probabilidades. "
            "O que você gostaria de saber?"
        )

    # Top opportunities
    if any(w in q for w in ["melhor", "top", "principais", "oportunidades", "valor"]) and any(w in q for w in ["hoje", "jogos", "partidas"]):
        if not opp_lines:
            return "📊 No momento não há oportunidades com dados suficientes para análise. Tente novamente quando houver mais partidas agendadas."
        response = "📊 **Melhores oportunidades de hoje:**\n\n"
        for i, line in enumerate(opp_lines[:5]):
            # Parse the line
            parts = line.split("|")
            response += f"{i+1}. {parts[1].strip()} → {parts[3].strip()} | {parts[2].strip()}\n"
        response += "\n⚠️ Lembre-se: probabilidades não garantem resultados. Estas são estimativas baseadas em modelos estatísticos."
        return response

    # EV query
    if "ev" in q or "valor esperado" in q:
        return (
            "📈 **Valor Esperado (EV)** é a diferença entre a probabilidade estimada pelo nosso modelo "
            "e a probabilidade implícita nas odds das casas de apostas.\n\n"
            "- EV positivo: o modelo acredita que a odd oferece valor\n"
            "- EV negativo: a odd não compensa o risco\n\n"
            "Exemplo: se o modelo estima 60% de chance e a odd é 2.00 (50% implícito), "
            "o EV é de +20% — uma oportunidade de valor."
        )

    # Compare teams
    if "vs" in q or " x " in q or "contra" in q:
        # Extract team names
        teams = re.findall(r'([A-Za-zÀ-ÿ\s]+?)\s*(?:vs|x|contra)\s*([A-Za-zÀ-ÿ\s]+)', q, re.IGNORECASE)
        if teams:
            t1, t2 = teams[0]
            return (
                f"⚽ **Comparação: {t1.strip()} vs {t2.strip()}**\n\n"
                f"Para uma análise detalhada, acesse a página da partida na plataforma. "
                f"Lá você encontrará:\n"
                f"- Probabilidades 1X2, Over/Under, Ambas Marcam\n"
                f"- BetVision Score e Valor Esperado por mercado\n"
                f"- Comparativo estatístico completo\n\n"
                f"Use o menu **Jogos** para encontrar esta partida."
            )

    # Explain score
    if "score" in q or "pontuação" in q or "betvision" in q:
        return (
            "🎯 **BetVision Score (0-100)** é nossa métrica composta que avalia a qualidade de uma oportunidade.\n\n"
            "O score combina:\n"
            "- **35%** — Valor Esperado (EV)\n"
            "- **25%** — Confiança do modelo\n"
            "- **20%** — Qualidade dos dados\n"
            "- **10%** — Estabilidade da previsão\n"
            "- **10%** — Consenso entre modelos\n\n"
            "Quanto maior o score, mais confiável é a oportunidade segundo nossos critérios."
        )

    # Risk
    if "risco" in q:
        return (
            "🛡️ **Índice de Risco** é calculado considerando:\n\n"
            "- Variância estatística\n"
            "- Volatilidade das odds\n"
            "- Qualidade e cobertura dos dados\n"
            "- Divergência entre modelos\n"
            "- Contexto da partida (lesões, importância)\n\n"
            "Níveis: **Baixo** 🟢 | **Moderado** 🟡 | **Alto** 🟠 | **Muito Alto** 🔴"
        )

    # Default / general match info
    if opp_lines:
        top = opp_lines[0]
        response = (
            f"📊 Analisei os dados disponíveis e encontrei {len(opp_lines)} oportunidades. "
            f"A principal é: **{top.split('|')[1].strip()}** com Score {top.split('Score:')[1].split('|')[0].strip() if 'Score:' in top else 'N/A'}.\n\n"
            f"Use o menu **Oportunidades** para ver o ranking completo com filtros."
        )
        return response

    return (
        "🤔 Não consegui interpretar exatamente sua pergunta. Tente perguntar sobre:\n\n"
        "• \"Quais as melhores oportunidades de hoje?\"\n"
        "• \"Compare Palmeiras vs Flamengo\"\n"
        "• \"O que é Valor Esperado?\"\n"
        "• \"Como funciona o BetVision Score?\"\n"
        "• \"Explique o índice de risco\""
    )


@router.post("/chat")
async def chat(
    question: str = Query(..., min_length=3, max_length=500),
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Chat with Hermes Agent — ask questions about matches, opportunities, and metrics."""
    # Get current data for context
    engine = OpportunityEngine(db)
    opps = await engine.generate_opportunities(limit=10, min_ev=-100)
    opportunities_data = [
        {
            "rank": o.rank_position,
            "betvision_score": o.betvision_score,
            "home_team": o.home_team,
            "away_team": o.away_team,
            "competition": o.competition,
            "market": o.market_slug,
            "selection": o.selection_name,
            "best_odd": o.best_odd,
            "expected_value_pct": o.expected_value_pct,
            "model_probability": o.model_probability,
            "risk_level": o.risk_level,
            "kickoff_time": o.kickoff_time.isoformat(),
        }
        for o in opps[:10]
    ]

    catalog = CatalogService(db)
    matches, _ = await catalog.list_matches(page_size=10)
    matches_data = [
        {
            "home_team": m.home_team.name,
            "away_team": m.away_team.name,
            "competition": m.season.competition.name if m.season and m.season.competition else "N/A",
            "kickoff_time": m.kickoff_time.isoformat(),
            "status": m.status,
        }
        for m in matches
    ]

    context = build_context(matches_data, opportunities_data)
    answer = answer_query(question, context)

    return {
        "question": question,
        "answer": answer,
        "model": "hermes-mvp",
        "disclaimer": "⚠️ As análises do Hermes são baseadas em modelos estatísticos e não constituem garantia de resultados. Aposte com responsabilidade.",
    }
