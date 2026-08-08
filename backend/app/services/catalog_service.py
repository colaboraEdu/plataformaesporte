"""Catalog service: competitions, matches, teams, etc."""

import math
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import func, or_, select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload, selectinload

from app.models.sports import (
    Competition,
    Country,
    Match,
    Player,
    Referee,
    Season,
    Stadium,
    Team,
)
from app.models.odds import Bookmaker, Market, Selection


class CatalogService:
    """Handles sports catalog queries."""

    def __init__(self, db: AsyncSession):
        self.db = db

    # --- Countries ---

    async def list_countries(self, active_only: bool = True) -> list[Country]:
        query = select(Country)
        if active_only:
            query = query.where(Country.is_active == True)
        query = query.order_by(Country.name)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    # --- Competitions ---

    async def list_competitions(
        self,
        country_id: Optional[uuid.UUID] = None,
        division: Optional[int] = None,
        active_only: bool = True,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Competition], int]:
        query = select(Competition).options(joinedload(Competition.country))
        count_query = select(func.count(Competition.id))

        if country_id:
            query = query.where(Competition.country_id == country_id)
            count_query = count_query.where(Competition.country_id == country_id)
        if division is not None:
            query = query.where(Competition.division == division)
            count_query = count_query.where(Competition.division == division)
        if active_only:
            query = query.where(Competition.is_active == True)
            count_query = count_query.where(Competition.is_active == True)

        # Total
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0

        # Pagination
        query = query.order_by(Competition.priority.desc(), Competition.name)
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(query)
        items = list(result.unique().scalars().all())

        return items, total

    # --- Matches ---

    async def list_matches(
        self,
        competition_id: Optional[uuid.UUID] = None,
        team_id: Optional[uuid.UUID] = None,
        status: Optional[str] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        country_id: Optional[uuid.UUID] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[Match], int]:
        query = (
            select(Match)
            .options(
                joinedload(Match.home_team).joinedload(Team.country),
                joinedload(Match.away_team).joinedload(Team.country),
                joinedload(Match.stadium),
                joinedload(Match.season).joinedload(Season.competition).joinedload(Competition.country),
            )
        )
        count_query = select(func.count(Match.id))

        if competition_id:
            # Filter through season
            query = query.join(Match.season).where(Season.competition_id == competition_id)
            count_query = count_query.join(Match.season).where(Season.competition_id == competition_id)

        if team_id:
            query = query.where(
                or_(Match.home_team_id == team_id, Match.away_team_id == team_id)
            )
            count_query = count_query.where(
                or_(Match.home_team_id == team_id, Match.away_team_id == team_id)
            )

        if status:
            query = query.where(Match.status == status)
            count_query = count_query.where(Match.status == status)

        if date_from:
            query = query.where(Match.kickoff_time >= date_from)
            count_query = count_query.where(Match.kickoff_time >= date_from)

        if date_to:
            query = query.where(Match.kickoff_time <= date_to)
            count_query = count_query.where(Match.kickoff_time <= date_to)

        if country_id:
            query = query.join(Match.home_team).where(Team.country_id == country_id)
            count_query = count_query.join(Match.home_team).where(Team.country_id == country_id)

        # Total
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0

        # Order and paginate
        query = query.order_by(Match.kickoff_time.asc())
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(query)
        items = list(result.unique().scalars().all())

        return items, total

    async def get_match(self, match_id: uuid.UUID) -> Optional[Match]:
        result = await self.db.execute(
            select(Match)
            .options(
                joinedload(Match.home_team).joinedload(Team.country),
                joinedload(Match.away_team).joinedload(Team.country),
                joinedload(Match.stadium),
                joinedload(Match.season).joinedload(Season.competition).joinedload(Competition.country),
            )
            .where(Match.id == match_id)
        )
        return result.unique().scalar_one_or_none()

    # --- Teams ---

    async def list_teams(
        self,
        country_id: Optional[uuid.UUID] = None,
        competition_id: Optional[uuid.UUID] = None,
        search: Optional[str] = None,
        active_only: bool = True,
        page: int = 1,
        page_size: int = 50,
    ) -> tuple[list[Team], int]:
        query = select(Team).options(joinedload(Team.country))
        count_query = select(func.count(Team.id))

        if country_id:
            query = query.where(Team.country_id == country_id)
            count_query = count_query.where(Team.country_id == country_id)
        if active_only:
            query = query.where(Team.is_active == True)
            count_query = count_query.where(Team.is_active == True)
        if search:
            query = query.where(Team.name.ilike(f"%{search}%"))
            count_query = count_query.where(Team.name.ilike(f"%{search}%"))

        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0

        query = query.order_by(Team.name)
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(query)
        items = list(result.unique().scalars().all())

        return items, total

    # --- Markets ---

    async def list_markets(self, category: Optional[str] = None) -> list[Market]:
        query = select(Market)
        if category:
            query = query.where(Market.category == category)
        query = query.where(Market.is_active == True)
        query = query.order_by(Market.category, Market.name)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_market_with_selections(self, market_id: uuid.UUID) -> Optional[Market]:
        result = await self.db.execute(
            select(Market)
            .options(selectinload(Market.selections))
            .where(Market.id == market_id)
        )
        return result.unique().scalar_one_or_none()

    # --- Bookmakers ---

    async def list_bookmakers(self, active_only: bool = True) -> list[Bookmaker]:
        query = select(Bookmaker)
        if active_only:
            query = query.where(Bookmaker.is_active == True)
        query = query.order_by(Bookmaker.name)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    # --- Search ---

    async def search(self, query_str: str, limit: int = 10) -> dict:
        """Global search across teams, players, competitions."""
        teams_result = await self.db.execute(
            select(Team)
            .where(Team.name.ilike(f"%{query_str}%"), Team.is_active == True)
            .limit(limit)
        )
        teams = list(teams_result.scalars().all())

        competitions_result = await self.db.execute(
            select(Competition)
            .where(Competition.name.ilike(f"%{query_str}%"), Competition.is_active == True)
            .limit(limit)
        )
        competitions = list(competitions_result.scalars().all())

        players_result = await self.db.execute(
            select(Player)
            .where(Player.name.ilike(f"%{query_str}%"), Player.is_active == True)
            .limit(limit)
        )
        players = list(players_result.scalars().all())

        return {
            "teams": teams,
            "competitions": competitions,
            "players": players,
        }
