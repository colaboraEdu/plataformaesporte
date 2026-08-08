"""Strategy and Backtesting API endpoints."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_auth
from app.services.strategy_service import StrategyService

router = APIRouter(prefix="/strategies", tags=["Strategies"])


@router.post("")
async def create_strategy(
    name: str = Query(..., min_length=1),
    description: Optional[str] = Query(None),
    market: str = Query("1x2"),
    min_odd: float = Query(1.01),
    max_odd: float = Query(10.0),
    min_probability: float = Query(0.0),
    min_ev: float = Query(0.0),
    max_risk: str = Query("high"),
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Create a new strategy with rules."""
    rules = [
        {"field": "market", "operator": "eq", "value": market, "logic_operator": "AND", "sort_order": 0},
        {"field": "odd_min", "operator": "gte", "value": str(min_odd), "logic_operator": "AND", "sort_order": 1},
        {"field": "odd_max", "operator": "lte", "value": str(max_odd), "logic_operator": "AND", "sort_order": 2},
        {"field": "prob_min", "operator": "gte", "value": str(min_probability), "logic_operator": "AND", "sort_order": 3},
        {"field": "ev_min", "operator": "gte", "value": str(min_ev), "logic_operator": "AND", "sort_order": 4},
        {"field": "risk_max", "operator": "lte", "value": max_risk, "logic_operator": "AND", "sort_order": 5},
    ]

    service = StrategyService(db)
    strategy = await service.create_strategy(
        user_id=uuid.UUID(user_id),
        name=name,
        description=description,
        rules=rules,
    )
    return {
        "id": str(strategy.id),
        "name": strategy.name,
        "description": strategy.description,
        "is_active": strategy.is_active,
        "rules_count": len(rules),
        "created_at": strategy.created_at.isoformat(),
    }


@router.get("")
async def list_strategies(
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """List all strategies for the current user."""
    service = StrategyService(db)
    strategies = await service.list_strategies(uuid.UUID(user_id))
    return [
        {
            "id": str(s.id),
            "name": s.name,
            "description": s.description,
            "is_active": s.is_active,
            "is_public": s.is_public,
            "total_entries": s.total_entries,
            "correct_entries": s.correct_entries,
            "roi_pct": s.roi_pct,
            "yield_pct": s.yield_pct,
            "created_at": s.created_at.isoformat(),
            "updated_at": s.updated_at.isoformat(),
        }
        for s in strategies
    ]


@router.get("/{strategy_id}")
async def get_strategy(
    strategy_id: uuid.UUID,
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Get a single strategy."""
    service = StrategyService(db)
    strategy = await service.get_strategy(strategy_id, uuid.UUID(user_id))
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")

    return {
        "id": str(strategy.id),
        "name": strategy.name,
        "description": strategy.description,
        "is_active": strategy.is_active,
        "is_public": strategy.is_public,
        "total_entries": strategy.total_entries,
        "correct_entries": strategy.correct_entries,
        "roi_pct": strategy.roi_pct,
        "yield_pct": strategy.yield_pct,
        "created_at": strategy.created_at.isoformat(),
        "rules": [
            {"field": r.field, "operator": r.operator, "value": r.value}
            for r in strategy.rules
        ] if strategy.rules else [],
    }


@router.put("/{strategy_id}/toggle")
async def toggle_strategy(
    strategy_id: uuid.UUID,
    active: bool = Query(True),
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Activate or deactivate a strategy."""
    service = StrategyService(db)
    strategy = await service.toggle_strategy(strategy_id, uuid.UUID(user_id), active)
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    return {"message": f"Strategy {'activated' if active else 'deactivated'}", "is_active": active}


@router.delete("/{strategy_id}")
async def delete_strategy(
    strategy_id: uuid.UUID,
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Delete a strategy."""
    service = StrategyService(db)
    deleted = await service.delete_strategy(strategy_id, uuid.UUID(user_id))
    if not deleted:
        raise HTTPException(status_code=404, detail="Strategy not found")
    return {"message": "Strategy deleted"}


# ── Backtesting ──────────────────────────────────────────────────────────

@router.post("/{strategy_id}/backtest")
async def run_backtest(
    strategy_id: uuid.UUID,
    start_date: str = Query(..., description="YYYY-MM-DD"),
    end_date: str = Query(..., description="YYYY-MM-DD"),
    initial_bankroll: float = Query(1000.0, gt=0),
    stake_type: str = Query("fixed", description="fixed, percentage, kelly"),
    stake_value: float = Query(10.0, gt=0),
    odds_min: Optional[float] = Query(None),
    odds_max: Optional[float] = Query(None),
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Run a backtest for a strategy."""
    try:
        start_dt = datetime.fromisoformat(start_date).replace(tzinfo=timezone.utc)
        end_dt = datetime.fromisoformat(end_date).replace(tzinfo=timezone.utc)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

    service = StrategyService(db)
    try:
        backtest = await service.run_backtest(
            strategy_id=strategy_id,
            user_id=uuid.UUID(user_id),
            start_date=start_dt,
            end_date=end_dt,
            initial_bankroll=initial_bankroll,
            stake_type=stake_type,
            stake_value=stake_value,
            odds_min=odds_min,
            odds_max=odds_max,
        )

        # Get the latest result
        result = backtest.results[-1] if backtest.results else None

        return {
            "backtest_id": str(backtest.id),
            "status": backtest.status,
            "start_date": start_date,
            "end_date": end_date,
            "initial_bankroll": initial_bankroll,
            "results": {
                "total_entries": result.total_entries if result else 0,
                "wins": result.wins if result else 0,
                "losses": result.losses if result else 0,
                "hit_rate": result.hit_rate if result else 0,
                "profit_loss": result.profit_loss if result else 0,
                "roi_pct": result.roi_pct if result else 0,
                "yield_pct": result.yield_pct if result else 0,
                "final_bankroll": result.final_bankroll if result else initial_bankroll,
                "max_drawdown_pct": result.max_drawdown_pct if result else 0,
                "max_losing_streak": result.max_losing_streak if result else 0,
            } if result else None,
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{strategy_id}/backtests")
async def list_backtests(
    strategy_id: uuid.UUID,
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """List backtests for a strategy."""
    service = StrategyService(db)
    # Verify strategy belongs to user
    strategy = await service.get_strategy(strategy_id, uuid.UUID(user_id))
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")

    backtests = await service.list_backtests(strategy_id)
    return [
        {
            "id": str(bt.id),
            "status": bt.status,
            "start_date": bt.start_date.isoformat(),
            "end_date": bt.end_date.isoformat(),
            "initial_bankroll": bt.initial_bankroll,
            "stake_type": bt.stake_type,
            "stake_value": bt.stake_value,
            "created_at": bt.created_at.isoformat(),
            "completed_at": bt.completed_at.isoformat() if bt.completed_at else None,
            "result": {
                "total_entries": bt.results[0].total_entries,
                "wins": bt.results[0].wins,
                "hit_rate": bt.results[0].hit_rate,
                "profit_loss": bt.results[0].profit_loss,
                "roi_pct": bt.results[0].roi_pct,
                "final_bankroll": bt.results[0].final_bankroll,
                "max_drawdown_pct": bt.results[0].max_drawdown_pct,
            } if bt.results else None,
        }
        for bt in backtests
    ]


# ── History ──────────────────────────────────────────────────────────────

@router.get("/history/predictions")
async def get_prediction_history(
    limit: int = Query(50, le=200),
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Get prediction/opportunity history."""
    service = StrategyService(db)
    history = await service.get_prediction_history(
        user_id=uuid.UUID(user_id),
        limit=limit,
    )
    return history
