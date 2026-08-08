"""GraphQL API endpoint using Strawberry."""

import uuid
from datetime import datetime, timezone
from typing import Optional

import strawberry
from strawberry.fastapi import GraphQLRouter
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.database import async_session_factory
from app.models.sports import Match, Team, Competition, Season, Country
from app.models.odds import Bookmaker, Market
from app.services.opportunity_service import OpportunityEngine


@strawberry.type
class TeamType:
    id: str
    name: str
    slug: str
    logo_url: Optional[str] = None


@strawberry.type
class CompetitionType:
    id: str
    name: str
    slug: str
    country_name: Optional[str] = None


@strawberry.type
class MatchType:
    id: str
    home_team: TeamType
    away_team: TeamType
    competition: Optional[CompetitionType] = None
    kickoff_time: str
    status: str
    home_score: Optional[int] = None
    away_score: Optional[int] = None


@strawberry.type
class OpportunityType:
    rank: int
    score: float
    home_team: str
    away_team: str
    competition: str
    market: str
    selection: str
    best_odd: float
    expected_value_pct: float
    confidence: float
    risk_level: str


@strawberry.type
class Query:
    @strawberry.field
    async def matches(
        self,
        status: Optional[str] = None,
        limit: int = 20,
    ) -> list[MatchType]:
        async with async_session_factory() as db:
            query = (
                select(Match)
                .options(
                    joinedload(Match.home_team),
                    joinedload(Match.away_team),
                    joinedload(Match.season).joinedload(Season.competition).joinedload(Competition.country),
                )
                .order_by(Match.kickoff_time.asc())
                .limit(limit)
            )
            if status:
                query = query.where(Match.status == status)

            result = await db.execute(query)
            matches = list(result.unique().scalars().all())

            return [
                MatchType(
                    id=str(m.id),
                    home_team=TeamType(id=str(m.home_team.id), name=m.home_team.name, slug=m.home_team.slug),
                    away_team=TeamType(id=str(m.away_team.id), name=m.away_team.name, slug=m.away_team.slug),
                    competition=CompetitionType(
                        id=str(m.season.competition.id),
                        name=m.season.competition.name,
                        slug=m.season.competition.slug,
                        country_name=m.season.competition.country.name if m.season.competition.country else None,
                    ) if m.season and m.season.competition else None,
                    kickoff_time=m.kickoff_time.isoformat(),
                    status=m.status,
                    home_score=m.home_score,
                    away_score=m.away_score,
                )
                for m in matches
            ]

    @strawberry.field
    async def opportunities(self, limit: int = 10) -> list[OpportunityType]:
        async with async_session_factory() as db:
            engine = OpportunityEngine(db)
            opps = await engine.generate_opportunities(limit=limit)
            return [
                OpportunityType(
                    rank=o.rank_position,
                    score=o.betvision_score,
                    home_team=o.home_team,
                    away_team=o.away_team,
                    competition=o.competition,
                    market=o.market_slug,
                    selection=o.selection_name,
                    best_odd=o.best_odd,
                    expected_value_pct=o.expected_value_pct,
                    confidence=o.confidence,
                    risk_level=o.risk_level,
                )
                for o in opps
            ]

    @strawberry.field
    async def match(self, match_id: str) -> Optional[MatchType]:
        async with async_session_factory() as db:
            result = await db.execute(
                select(Match)
                .options(
                    joinedload(Match.home_team),
                    joinedload(Match.away_team),
                    joinedload(Match.season).joinedload(Season.competition).joinedload(Competition.country),
                )
                .where(Match.id == match_id)
            )
            m = result.unique().scalar_one_or_none()
            if not m:
                return None
            return MatchType(
                id=str(m.id),
                home_team=TeamType(id=str(m.home_team.id), name=m.home_team.name, slug=m.home_team.slug),
                away_team=TeamType(id=str(m.away_team.id), name=m.away_team.name, slug=m.away_team.slug),
                competition=CompetitionType(
                    id=str(m.season.competition.id),
                    name=m.season.competition.name,
                    slug=m.season.competition.slug,
                ) if m.season and m.season.competition else None,
                kickoff_time=m.kickoff_time.isoformat(),
                status=m.status,
                home_score=m.home_score,
                away_score=m.away_score,
            )


schema = strawberry.Schema(query=Query)
graphql_app = GraphQLRouter(schema)
