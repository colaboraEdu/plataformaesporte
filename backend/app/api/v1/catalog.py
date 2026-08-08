"""Catalog API endpoints: competitions, matches, teams, countries."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.catalog import (
    CompetitionListResponse,
    CompetitionResponse,
    CountryResponse,
    MatchListResponse,
    MatchResponse,
    TeamResponse,
)
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/catalog", tags=["Catalog"])


# ── Countries ──────────────────────────────────────────────────────────────────

@router.get("/countries", response_model=list[CountryResponse])
async def list_countries(db: AsyncSession = Depends(get_db)):
    """List all countries with active football data."""
    service = CatalogService(db)
    countries = await service.list_countries()
    return countries


# ── Competitions ───────────────────────────────────────────────────────────────

@router.get("/competitions", response_model=CompetitionListResponse)
async def list_competitions(
    country_id: Optional[uuid.UUID] = Query(None, description="Filter by country"),
    division: Optional[int] = Query(None, description="Filter by division (1, 2, ...)"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List competitions with optional filters."""
    service = CatalogService(db)
    items, total = await service.list_competitions(
        country_id=country_id,
        division=division,
        page=page,
        page_size=page_size,
    )
    return CompetitionListResponse(
        items=[CompetitionResponse.model_validate(c) for c in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size if total else 0,
    )


@router.get("/competitions/{competition_id}", response_model=CompetitionResponse)
async def get_competition(
    competition_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get a single competition by ID."""
    from sqlalchemy import select
    from sqlalchemy.orm import joinedload
    from app.models.sports import Competition

    result = await db.execute(
        select(Competition)
        .options(joinedload(Competition.country))
        .where(Competition.id == competition_id)
    )
    competition = result.unique().scalar_one_or_none()
    if not competition:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Competition not found")
    return competition


# ── Teams ──────────────────────────────────────────────────────────────────────

@router.get("/teams", response_model=list[TeamResponse])
async def list_teams(
    country_id: Optional[uuid.UUID] = Query(None),
    search: Optional[str] = Query(None, min_length=2),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List teams with optional search and country filter."""
    service = CatalogService(db)
    items, total = await service.list_teams(
        country_id=country_id,
        search=search,
        page=page,
        page_size=page_size,
    )
    return [TeamResponse.model_validate(t) for t in items]


@router.get("/teams/{team_id}", response_model=TeamResponse)
async def get_team(team_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Get a single team by ID."""
    from sqlalchemy import select
    from sqlalchemy.orm import joinedload
    from app.models.sports import Team

    result = await db.execute(
        select(Team)
        .options(joinedload(Team.country))
        .where(Team.id == team_id)
    )
    team = result.unique().scalar_one_or_none()
    if not team:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Team not found")
    return team


# ── Matches ────────────────────────────────────────────────────────────────────

@router.get("/matches", response_model=MatchListResponse)
async def list_matches(
    competition_id: Optional[uuid.UUID] = Query(None),
    team_id: Optional[uuid.UUID] = Query(None),
    status: Optional[str] = Query(None, description="scheduled, live, finished"),
    date_from: Optional[datetime] = Query(None),
    date_to: Optional[datetime] = Query(None),
    country_id: Optional[uuid.UUID] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """List matches with comprehensive filtering."""
    service = CatalogService(db)
    items, total = await service.list_matches(
        competition_id=competition_id,
        team_id=team_id,
        status=status,
        date_from=date_from,
        date_to=date_to,
        country_id=country_id,
        page=page,
        page_size=page_size,
    )
    return MatchListResponse(
        items=[MatchResponse.model_validate(m) for m in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size if total else 0,
    )


@router.get("/matches/today", response_model=MatchListResponse)
async def list_today_matches(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """List matches happening today."""
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start.replace(hour=23, minute=59, second=59)

    service = CatalogService(db)
    items, total = await service.list_matches(
        date_from=today_start,
        date_to=today_end,
        page=page,
        page_size=page_size,
    )
    return MatchListResponse(
        items=[MatchResponse.model_validate(m) for m in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size if total else 0,
    )


@router.get("/matches/live", response_model=MatchListResponse)
async def list_live_matches(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """List currently live matches."""
    service = CatalogService(db)
    items, total = await service.list_matches(
        status="live",
        page=page,
        page_size=page_size,
    )
    return MatchListResponse(
        items=[MatchResponse.model_validate(m) for m in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=(total + page_size - 1) // page_size if total else 0,
    )


@router.get("/matches/{match_id}", response_model=MatchResponse)
async def get_match(match_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Get a single match with full details."""
    service = CatalogService(db)
    match = await service.get_match(match_id)
    if not match:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found")
    return match


# ── Search ─────────────────────────────────────────────────────────────────────

@router.get("/search")
async def search(
    q: str = Query(..., min_length=2, max_length=100),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Global search across teams, competitions, and players."""
    service = CatalogService(db)
    results = await service.search(q, limit=limit)
    return {
        "teams": [
            {"id": str(t.id), "name": t.name, "slug": t.slug, "logo_url": t.logo_url}
            for t in results["teams"]
        ],
        "competitions": [
            CompetitionResponse.model_validate(c) for c in results["competitions"]
        ],
        "players": [
            {"id": str(p.id), "name": p.name, "position": p.position}
            for p in results["players"]
        ],
        "query": q,
    }
