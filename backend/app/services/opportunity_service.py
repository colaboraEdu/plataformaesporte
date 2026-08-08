"""Opportunity ranking engine — finds, ranks, and explains betting opportunities."""

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.sports import Match, Team, Season, Competition
from app.models.odds import Bookmaker, Market, OddsSnapshot, Selection
from app.services.odds_service import (
    betvision_score,
    calculate_ev,
    confidence_interval,
    risk_level,
)

# Default Elo ratings for teams without explicit data
DEFAULT_ELO_MAP = {
    "flamengo": 1750, "palmeiras": 1780, "sao-paulo": 1680,
    "corinthians": 1650, "santos": 1600, "gremio": 1670,
    "internacional": 1660, "atletico-mg": 1700, "fluminense": 1640,
    "botafogo": 1720, "cruzeiro": 1580, "vasco": 1530,
    "fortaleza": 1620, "bahia": 1550, "athletico-pr": 1610, "bragantino": 1600,
    "manchester-city": 1950, "arsenal": 1850, "liverpool": 1900,
    "chelsea": 1800, "manchester-united": 1780, "real-madrid": 1980,
    "barcelona": 1900, "atletico-madrid": 1830, "inter-milan": 1880,
    "milan": 1800, "juventus": 1820, "bayern": 1920, "dortmund": 1800,
    "psg": 1900, "benfica": 1750, "porto": 1730, "ajax": 1750,
    "boca-juniors": 1700, "river-plate": 1720,
}

HOME_ADVANTAGE = 100  # Elo points


@dataclass
class OpportunityResult:
    """A ranked opportunity."""

    match_id: uuid.UUID
    market_slug: str
    selection_slug: str
    selection_name: str

    # Teams
    home_team: str
    away_team: str
    competition: str
    kickoff_time: datetime

    # Odds
    best_odd: float
    best_bookmaker: str

    # Analysis
    model_probability: float
    implied_probability: float
    expected_value_pct: float
    confidence: float
    risk_score: float
    risk_level: str
    betvision_score: float
    rank_position: int

    # Quality
    data_quality_score: float
    stability_score: float

    # Explanation
    explanation: str = ""


class OpportunityEngine:
    """Generates and ranks betting opportunities from match data."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def generate_opportunities(
        self,
        competition_id: Optional[uuid.UUID] = None,
        country_id: Optional[uuid.UUID] = None,
        market_slugs: Optional[list[str]] = None,
        min_probability: float = 0.0,
        max_probability: float = 1.0,
        min_ev: float = 0.0,
        min_odd: float = 1.0,
        max_odd: float = 999.0,
        status_filter: Optional[str] = "scheduled",
        limit: int = 50,
    ) -> list[OpportunityResult]:
        """Generate ranked opportunities based on filters.

        For MVP: Uses Elo + Poisson simulation with seed odds data.
        In production, this would use real odds from providers and trained ML models.
        """
        # Get matches with teams
        query = (
            select(Match)
            .options(
                joinedload(Match.home_team),
                joinedload(Match.away_team),
                joinedload(Match.season).joinedload(Season.competition),
            )
            .where(Match.status == (status_filter or "scheduled"))
        )

        if competition_id:
            query = query.join(Match.season).where(Season.competition_id == competition_id)
        if country_id:
            query = query.join(Match.home_team).where(Team.country_id == country_id)

        query = query.order_by(Match.kickoff_time.asc()).limit(200)
        result = await self.db.execute(query)
        matches = list(result.unique().scalars().all())

        # Get markets
        if market_slugs:
            market_query = select(Market).where(Market.slug.in_(market_slugs))
        else:
            # Default MVP markets
            market_query = select(Market).where(
                Market.slug.in_(["1x2", "over-under-25", "both-to-score"])
            )
        market_result = await self.db.execute(market_query)
        markets = list(market_result.scalars().all())

        # Generate opportunities
        opportunities: list[OpportunityResult] = []

        for match in matches:
            home_elo = DEFAULT_ELO_MAP.get(match.home_team.slug, 1500)
            away_elo = DEFAULT_ELO_MAP.get(match.away_team.slug, 1500)

            for market in markets:
                # Generate simulated odds and analysis for each market
                match_opportunities = self._analyze_market(
                    match=match,
                    market=market,
                    home_elo=home_elo,
                    away_elo=away_elo,
                )
                opportunities.extend(match_opportunities)

        # Apply post-filters
        opportunities = [
            o for o in opportunities
            if min_probability <= o.model_probability <= max_probability
            and o.expected_value_pct >= min_ev
            and min_odd <= o.best_odd <= max_odd
        ]

        # Sort by BetVision Score and assign ranks
        opportunities.sort(key=lambda x: x.betvision_score, reverse=True)
        for i, opp in enumerate(opportunities[:limit]):
            opp.rank_position = i + 1

        return opportunities[:limit]

    def _analyze_market(
        self,
        match: Match,
        market: Market,
        home_elo: float,
        away_elo: float,
    ) -> list[OpportunityResult]:
        """Analyze a single market for a match, generating opportunities.

        MVP: Uses Elo-based probabilities with simulated odds.
        """
        opportunities = []

        # Calculate Elo win/draw/loss probabilities
        adjusted_home = home_elo + HOME_ADVANTAGE
        elo_diff = adjusted_home - away_elo

        # Simple Elo-based probability
        import math
        exp_home = 1.0 / (1.0 + math.pow(10, -elo_diff / 400.0))
        draw_factor = math.exp(-(elo_diff ** 2) / (2 * 400 ** 2))
        prob_draw = min(0.30, max(0.08, 0.25 * draw_factor))
        prob_home = exp_home - prob_draw / 2
        prob_away = (1 - exp_home) - prob_draw / 2
        prob_home = max(0.05, prob_home)
        prob_away = max(0.05, prob_away)

        comp_name = match.season.competition.name if match.season and match.season.competition else "Unknown"

        # Simulated bookmaker odds (in production: from real providers)
        # Apply a slight margin to model probabilities
        margin_factor = 1.03  # 3% margin (tighter for MVP demo)

        if market.slug == "1x2":
            # Generate simulated odds for 1X2
            fair_odds_home = 1.0 / prob_home if prob_home > 0 else 50.0
            fair_odds_draw = 1.0 / prob_draw if prob_draw > 0 else 50.0
            fair_odds_away = 1.0 / prob_away if prob_away > 0 else 50.0

            # Apply bookmaker margin
            odd_home = round(fair_odds_home / margin_factor, 2)
            odd_draw = round(fair_odds_draw / margin_factor, 2)
            odd_away = round(fair_odds_away / margin_factor, 2)

            selections_map = {
                "home": (prob_home, odd_home),
                "draw": (prob_draw, odd_draw),
                "away": (prob_away, odd_away),
            }

            for sel_slug, (prob, odd) in selections_map.items():
                if odd < 1.01:
                    continue

                value_analysis = calculate_ev(prob, odd)
                if value_analysis.expected_value_pct < -15:
                    continue  # Skip very negative EV

                confidence_val = min(prob * 1.3, 0.95)  # Raw confidence estimate

                score = betvision_score(
                    ev_pct=value_analysis.expected_value_pct,
                    confidence=confidence_val,
                    data_quality=70.0,
                    stability=0.7,
                    model_consensus=0.8,
                )

                sel_name = {"home": "Casa", "draw": "Empate", "away": "Fora"}[sel_slug]

                opportunities.append(OpportunityResult(
                    match_id=match.id,
                    market_slug=market.slug,
                    selection_slug=sel_slug,
                    selection_name=sel_name,
                    home_team=match.home_team.name,
                    away_team=match.away_team.name,
                    competition=comp_name,
                    kickoff_time=match.kickoff_time,
                    best_odd=odd,
                    best_bookmaker="Bet365",
                    model_probability=round(prob, 4),
                    implied_probability=round(1.0 / odd, 4),
                    expected_value_pct=value_analysis.expected_value_pct,
                    confidence=round(confidence_val, 2),
                    risk_score=value_analysis.risk_score,
                    risk_level=risk_level(value_analysis.risk_score),
                    betvision_score=score,
                    rank_position=0,
                    data_quality_score=70.0,
                    stability_score=0.7,
                    explanation=self._generate_explanation(
                        match, market.slug, sel_slug, prob, value_analysis
                    ),
                ))

        elif market.slug == "over-under-25":
            # Estimate Over 2.5 probability from Elo
            # Higher Elo diff -> more goals
            goal_intensity = (home_elo + away_elo) / 3000  # ~0.5 for weak, ~1.3 for strong
            prob_over = min(0.85, max(0.20, goal_intensity * 0.6))
            prob_under = 1.0 - prob_over

            odd_over = round(1.0 / (prob_over * margin_factor), 2)
            odd_under = round(1.0 / (prob_under * margin_factor), 2)

            for sel_slug, prob, odd in [("over", prob_over, odd_over), ("under", prob_under, odd_under)]:
                if odd < 1.01:
                    continue

                value_analysis = calculate_ev(prob, odd)
                if value_analysis.expected_value_pct < -15:
                    continue

                confidence_val = min(prob * 1.2, 0.90)
                score = betvision_score(
                    ev_pct=value_analysis.expected_value_pct,
                    confidence=confidence_val,
                    data_quality=65.0,
                    stability=0.65,
                    model_consensus=0.75,
                )

                sel_name = "Over 2.5" if sel_slug == "over" else "Under 2.5"

                opportunities.append(OpportunityResult(
                    match_id=match.id,
                    market_slug=market.slug,
                    selection_slug=sel_slug,
                    selection_name=sel_name,
                    home_team=match.home_team.name,
                    away_team=match.away_team.name,
                    competition=comp_name,
                    kickoff_time=match.kickoff_time,
                    best_odd=odd,
                    best_bookmaker="Bet365",
                    model_probability=round(prob, 4),
                    implied_probability=round(1.0 / odd, 4),
                    expected_value_pct=value_analysis.expected_value_pct,
                    confidence=round(confidence_val, 2),
                    risk_score=value_analysis.risk_score,
                    risk_level=risk_level(value_analysis.risk_score),
                    betvision_score=score,
                    rank_position=0,
                    data_quality_score=65.0,
                    stability_score=0.65,
                    explanation=self._generate_explanation(
                        match, market.slug, sel_slug, prob, value_analysis
                    ),
                ))

        elif market.slug == "both-to-score":
            # BTTS probability from Elo
            attack_intensity = (home_elo + away_elo) / 3000
            prob_btts = min(0.75, max(0.25, attack_intensity * 0.55))
            prob_no_btts = 1.0 - prob_btts

            odd_yes = round(1.0 / (prob_btts * margin_factor), 2)
            odd_no = round(1.0 / (prob_no_btts * margin_factor), 2)

            for sel_slug, prob, odd in [("yes", prob_btts, odd_yes), ("no", prob_no_btts, odd_no)]:
                if odd < 1.01:
                    continue

                value_analysis = calculate_ev(prob, odd)
                if value_analysis.expected_value_pct < -15:
                    continue

                confidence_val = min(prob * 1.2, 0.90)
                score = betvision_score(
                    ev_pct=value_analysis.expected_value_pct,
                    confidence=confidence_val,
                    data_quality=65.0,
                    stability=0.65,
                    model_consensus=0.75,
                )

                sel_name = "Sim (BTTS)" if sel_slug == "yes" else "Não (BTTS)"

                opportunities.append(OpportunityResult(
                    match_id=match.id,
                    market_slug=market.slug,
                    selection_slug=sel_slug,
                    selection_name=sel_name,
                    home_team=match.home_team.name,
                    away_team=match.away_team.name,
                    competition=comp_name,
                    kickoff_time=match.kickoff_time,
                    best_odd=odd,
                    best_bookmaker="Bet365",
                    model_probability=round(prob, 4),
                    implied_probability=round(1.0 / odd, 4),
                    expected_value_pct=value_analysis.expected_value_pct,
                    confidence=round(confidence_val, 2),
                    risk_score=value_analysis.risk_score,
                    risk_level=risk_level(value_analysis.risk_score),
                    betvision_score=score,
                    rank_position=0,
                    data_quality_score=65.0,
                    stability_score=0.65,
                    explanation=self._generate_explanation(
                        match, market.slug, sel_slug, prob, value_analysis
                    ),
                ))

        return opportunities

    def _generate_explanation(
        self,
        match: Match,
        market_slug: str,
        selection_slug: str,
        probability: float,
        value_analysis,
    ) -> str:
        """Generate human-readable explanation for an opportunity."""
        market_names = {
            "1x2": "Resultado Final",
            "over-under-25": "Over/Under 2.5 Gols",
            "both-to-score": "Ambas Marcam",
        }

        factors = []
        if probability > 0.60:
            factors.append("alta probabilidade estimada")
        if value_analysis.expected_value_pct > 5:
            factors.append("valor esperado positivo significativo")
        elif value_analysis.expected_value_pct > 0:
            factors.append("valor esperado positivo")

        if value_analysis.risk_score < 0.3:
            factors.append("baixo risco")
        elif value_analysis.risk_score > 0.6:
            factors.append("risco elevado — cautela recomendada")

        market_display = market_names.get(market_slug, market_slug)
        explanation = (
            f"{match.home_team.name} vs {match.away_team.name} — "
            f"{market_display}: {probability:.0%} de probabilidade"
        )
        if factors:
            explanation += f" ({', '.join(factors)})"
        explanation += f". EV: {value_analysis.expected_value_pct:+.1f}%"

        return explanation
