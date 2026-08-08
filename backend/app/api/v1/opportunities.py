"""Opportunities API endpoints — the core of BetVision."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.sports import Match, Team, Season, Competition
from app.services.opportunity_service import OpportunityEngine

router = APIRouter(prefix="/opportunities", tags=["Opportunities"])


@router.get("")
async def list_opportunities(
    competition_id: Optional[uuid.UUID] = Query(None, description="Filter by competition"),
    country_id: Optional[uuid.UUID] = Query(None, description="Filter by country"),
    market: Optional[str] = Query(None, description="Market slug: 1x2, over-under-25, both-to-score"),
    min_probability: float = Query(0.0, ge=0, le=1, description="Minimum model probability"),
    max_probability: float = Query(1.0, ge=0, le=1, description="Maximum model probability"),
    min_ev: float = Query(-100, description="Minimum expected value %"),
    min_odd: float = Query(1.01, ge=1.01, description="Minimum decimal odd"),
    max_odd: float = Query(999.0, description="Maximum decimal odd"),
    min_score: int = Query(0, ge=0, le=100, description="Minimum BetVision Score"),
    status_filter: Optional[str] = Query("scheduled", description="Match status filter"),
    sort_by: str = Query("score", description="Sort: score, ev, probability, confidence, risk"),
    limit: int = Query(50, ge=1, le=200, description="Maximum results"),
    db: AsyncSession = Depends(get_db),
):
    """Generate and list ranked betting opportunities.

    This is the main endpoint — combines all filters and returns
    opportunities sorted by BetVision Score by default.
    """
    engine = OpportunityEngine(db)

    market_slugs = [market] if market else None

    opportunities = await engine.generate_opportunities(
        competition_id=competition_id,
        country_id=country_id,
        market_slugs=market_slugs,
        min_probability=min_probability,
        max_probability=max_probability,
        min_ev=min_ev,
        min_odd=min_odd,
        max_odd=max_odd,
        status_filter=status_filter,
        limit=limit * 2,  # Fetch extra for post-filtering
    )

    # Apply post-filters
    if min_score > 0:
        opportunities = [o for o in opportunities if o.betvision_score >= min_score]

    # Sort
    sort_keys = {
        "score": lambda o: o.betvision_score,
        "ev": lambda o: o.expected_value_pct,
        "probability": lambda o: o.model_probability,
        "confidence": lambda o: o.confidence,
        "risk": lambda o: -o.risk_score,  # Lower risk first
    }
    opportunities.sort(key=sort_keys.get(sort_by, sort_keys["score"]), reverse=sort_by != "risk")
    opportunities = opportunities[:limit]

    # Re-rank after sorting
    for i, opp in enumerate(opportunities):
        opp.rank_position = i + 1

    return {
        "total": len(opportunities),
        "opportunities": [
            {
                "rank": o.rank_position,
                "betvision_score": o.betvision_score,
                "match_id": str(o.match_id),
                "home_team": o.home_team,
                "away_team": o.away_team,
                "competition": o.competition,
                "kickoff_time": o.kickoff_time.isoformat(),
                "market": o.market_slug,
                "selection": o.selection_name,
                "selection_slug": o.selection_slug,
                "best_odd": o.best_odd,
                "best_bookmaker": o.best_bookmaker,
                "model_probability": o.model_probability,
                "implied_probability": o.implied_probability,
                "expected_value_pct": o.expected_value_pct,
                "confidence": o.confidence,
                "risk_score": o.risk_score,
                "risk_level": o.risk_level,
                "data_quality_score": o.data_quality_score,
                "stability_score": o.stability_score,
                "explanation": o.explanation,
                "generated_at": datetime.now(timezone.utc).isoformat(),
            }
            for o in opportunities
        ],
    }


@router.get("/match/{match_id}")
async def get_match_opportunities(
    match_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Get all opportunities for a specific match."""
    # Verify match exists
    from sqlalchemy.orm import joinedload

    result = await db.execute(
        select(Match)
        .options(
            joinedload(Match.home_team),
            joinedload(Match.away_team),
            joinedload(Match.season).joinedload(Season.competition),
        )
        .where(Match.id == match_id)
    )
    match = result.unique().scalar_one_or_none()
    if not match:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Match not found")

    engine = OpportunityEngine(db)
    opportunities = await engine.generate_opportunities(
        status_filter=None,  # Allow all statuses
        limit=200,
    )

    # Filter to just this match
    match_opps = [o for o in opportunities if o.match_id == match_id]

    for i, opp in enumerate(match_opps):
        opp.rank_position = i + 1

    return {
        "match_id": str(match_id),
        "home_team": match.home_team.name,
        "away_team": match.away_team.name,
        "total_opportunities": len(match_opps),
        "opportunities": [
            {
                "rank": o.rank_position,
                "betvision_score": o.betvision_score,
                "market": o.market_slug,
                "selection": o.selection_name,
                "best_odd": o.best_odd,
                "best_bookmaker": o.best_bookmaker,
                "model_probability": o.model_probability,
                "implied_probability": o.implied_probability,
                "expected_value_pct": o.expected_value_pct,
                "confidence": o.confidence,
                "risk_score": o.risk_score,
                "risk_level": o.risk_level,
                "explanation": o.explanation,
            }
            for o in match_opps
        ],
    }


@router.get("/dashboard")
async def dashboard_summary(db: AsyncSession = Depends(get_db)):
    """Get dashboard summary: top opportunities, live matches, highlights."""
    engine = OpportunityEngine(db)

    # Top 5 by score
    top_score = await engine.generate_opportunities(limit=5, min_ev=0)

    # Top 5 by EV
    top_ev = await engine.generate_opportunities(limit=5, min_ev=0)
    top_ev.sort(key=lambda o: o.expected_value_pct, reverse=True)

    # Live matches count
    live_result = await db.execute(
        select(Match).where(Match.status == "live")
    )
    live_matches = len(list(live_result.scalars().all()))

    # Today matches count
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start.replace(hour=23, minute=59, second=59)
    today_result = await db.execute(
        select(Match).where(Match.kickoff_time >= today_start, Match.kickoff_time <= today_end)
    )
    today_matches = len(list(today_result.scalars().all()))

    return {
        "top_opportunities": [
            {
                "rank": o.rank_position,
                "score": o.betvision_score,
                "match": f"{o.home_team} vs {o.away_team}",
                "market": o.market_slug,
                "selection": o.selection_name,
                "odd": o.best_odd,
                "ev_pct": o.expected_value_pct,
                "confidence": o.confidence,
            }
            for o in top_score[:5]
        ],
        "top_ev_opportunities": [
            {
                "rank": o.rank_position,
                "score": o.betvision_score,
                "match": f"{o.home_team} vs {o.away_team}",
                "selection": o.selection_name,
                "odd": o.best_odd,
                "ev_pct": o.expected_value_pct,
            }
            for o in top_ev[:5]
        ],
        "stats": {
            "today_matches": today_matches,
            "live_matches": live_matches,
            "total_opportunities": len(top_score),
        },
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
