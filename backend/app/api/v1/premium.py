"""Premium features API: Odds Comparison, Monte Carlo, Multi-bets, Bankroll."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.database import get_db
from app.core.deps import require_auth
from app.models.sports import Match, Team, Season, Competition
from app.models.bankroll import Bankroll, BankrollTransaction, BetRecord
from app.services.odds_comparison_service import OddsComparisonService
from app.services.monte_carlo_service import MonteCarloSimulator

router = APIRouter(prefix="/premium", tags=["Premium"])

# ── Odds Comparison ──────────────────────────────────────────────────────

@router.get("/odds-comparison/{match_id}")
async def compare_odds(
    match_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
):
    """Compare odds across all bookmakers for a match."""
    service = OddsComparisonService(db)
    comparisons = await service.compare_match_odds(match_id)

    return {
        "match_id": str(match_id),
        "total_markets": len(set(c.market for c in comparisons)),
        "comparisons": [
            {
                "market": c.market,
                "selection": c.selection,
                "best_odd": c.best_odd,
                "best_bookmaker": c.best_bookmaker,
                "worst_odd": c.worst_odd,
                "avg_odd": c.avg_odd,
                "median_odd": c.median_odd,
                "margin_pct": c.margin_pct,
                "total_bookmakers": c.total_bookmakers,
                "bookmaker_odds": c.bookmaker_odds,
            }
            for c in comparisons
        ],
    }


# ── Multi-bet Builder ────────────────────────────────────────────────────

@router.post("/multi-bet/build")
async def build_multi_bet(
    match_id: uuid.UUID = Query(...),
    target_odd: Optional[float] = Query(None),
    max_selections: int = Query(5, le=10),
    db: AsyncSession = Depends(get_db),
):
    """Build multi-bet combinations from a match's opportunities."""
    # Get odds comparison for the match
    service = OddsComparisonService(db)
    comparisons = await service.compare_match_odds(match_id)

    # Convert to selections format
    selections = []
    for c in comparisons:
        selections.append({
            "match_id": str(match_id),
            "market": c.market,
            "selection": c.selection,
            "odd": c.best_odd,
            "probability": 1.0 / c.best_odd if c.best_odd > 0 else 0.5,
        })

    combinations = service.build_multi_bet(
        selections=selections,
        target_odd=target_odd,
        max_selections=max_selections,
    )

    return {
        "match_id": str(match_id),
        "available_selections": len(selections),
        "combinations": combinations,
        "disclaimer": "⚠️ Múltiplas aumentam o risco. Seleções correlacionadas podem invalidar o cálculo de probabilidade conjunta.",
    }


# ── Monte Carlo Simulator ────────────────────────────────────────────────

@router.post("/monte-carlo/{match_id}")
async def run_monte_carlo(
    match_id: uuid.UUID,
    simulations: int = Query(10000, ge=1000, le=100000),
    db: AsyncSession = Depends(get_db),
):
    """Run Monte Carlo simulation for a match."""
    # Get match with teams
    result = await db.execute(
        select(Match)
        .options(joinedload(Match.home_team), joinedload(Match.away_team))
        .where(Match.id == match_id)
    )
    match = result.unique().scalar_one_or_none()
    if not match:
        raise HTTPException(status_code=404, detail="Match not found")

    # Use Elo-based defaults for team strengths
    DEFAULT_ELO = {
        "flamengo": 1750, "palmeiras": 1780, "sao-paulo": 1680,
        "corinthians": 1650, "santos": 1600, "gremio": 1670,
        "internacional": 1660, "atletico-mg": 1700, "fluminense": 1640,
        "botafogo": 1720, "cruzeiro": 1580, "vasco": 1530,
        "fortaleza": 1620, "bahia": 1550, "athletico-pr": 1610, "bragantino": 1600,
        "manchester-city": 1950, "arsenal": 1850, "liverpool": 1900,
        "chelsea": 1800, "manchester-united": 1780, "real-madrid": 1980,
        "barcelona": 1900, "bayern": 1920, "psg": 1900,
    }

    home_elo = DEFAULT_ELO.get(match.home_team.slug, 1500)
    away_elo = DEFAULT_ELO.get(match.away_team.slug, 1500)
    league_avg = 1500

    # Convert Elo to attack/defense strengths
    home_attack = max(0.5, 1.0 + (home_elo - league_avg) / 800)
    home_defense = max(0.5, 1.0 - (home_elo - league_avg) / 800)
    away_attack = max(0.5, 1.0 + (away_elo - league_avg) / 800)
    away_defense = max(0.5, 1.0 - (away_elo - league_avg) / 800)

    simulator = MonteCarloSimulator(seed=42)
    mc_result = simulator.simulate_match(
        home_attack=home_attack,
        home_defense=home_defense,
        away_attack=away_attack,
        away_defense=away_defense,
        simulations=simulations,
    )

    return {
        "match_id": str(match_id),
        "home_team": match.home_team.name,
        "away_team": match.away_team.name,
        "simulations": mc_result.simulations,
        "probabilities": {
            "home_win": mc_result.prob_home_win,
            "draw": mc_result.prob_draw,
            "away_win": mc_result.prob_away_win,
        },
        "expected_goals": {
            "home": mc_result.avg_home_goals,
            "away": mc_result.avg_away_goals,
        },
        "goal_distribution": mc_result.goal_distribution,
        "top_scorelines": mc_result.top_scorelines[:8],
        "over_under": {
            "over_05": mc_result.prob_over_05,
            "over_15": mc_result.prob_over_15,
            "over_25": mc_result.prob_over_25,
            "over_35": mc_result.prob_over_35,
        },
        "both_to_score": {
            "yes": mc_result.prob_btts_yes,
            "no": mc_result.prob_btts_no,
        },
        "confidence_intervals": {
            "home_goals_95": list(mc_result.confidence_95_home),
            "away_goals_95": list(mc_result.confidence_95_away),
        },
        "avg_corners": mc_result.avg_corners,
        "avg_cards": mc_result.avg_cards,
    }


# ── Bankroll Management ──────────────────────────────────────────────────

@router.get("/bankroll")
async def get_bankroll(
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Get user's bankroll."""
    result = await db.execute(
        select(Bankroll).where(Bankroll.user_id == user_id)
    )
    bankroll = result.scalar_one_or_none()

    if not bankroll:
        # Auto-create default bankroll
        bankroll = Bankroll(
            user_id=uuid.UUID(user_id),
            name="Minha Banca",
            initial_balance=0,
            current_balance=0,
        )
        db.add(bankroll)
        await db.flush()

    # Get recent transactions
    tx_result = await db.execute(
        select(BankrollTransaction)
        .where(BankrollTransaction.bankroll_id == bankroll.id)
        .order_by(BankrollTransaction.created_at.desc())
        .limit(20)
    )
    transactions = list(tx_result.scalars().all())

    # Get recent bets
    bets_result = await db.execute(
        select(BetRecord)
        .where(BetRecord.user_id == user_id)
        .order_by(BetRecord.created_at.desc())
        .limit(20)
    )
    bets = list(bets_result.scalars().all())

    return {
        "id": str(bankroll.id),
        "name": bankroll.name,
        "initial_balance": bankroll.initial_balance,
        "current_balance": bankroll.current_balance,
        "total_deposits": bankroll.total_deposits,
        "total_withdrawals": bankroll.total_withdrawals,
        "total_profit": bankroll.total_profit,
        "total_loss": bankroll.total_loss,
        "total_bets": bankroll.total_bets,
        "wins": bankroll.wins,
        "roi_pct": bankroll.roi_pct,
        "currency": bankroll.currency,
        "limits": {
            "stake_limit_pct": bankroll.stake_limit_pct,
            "daily_loss_limit": bankroll.daily_loss_limit,
            "stop_loss_pct": bankroll.stop_loss_pct,
        },
        "kelly": {
            "use_kelly": bankroll.use_kelly,
            "kelly_fraction": bankroll.kelly_fraction,
        },
        "recent_transactions": [
            {
                "id": str(t.id),
                "type": t.type,
                "amount": t.amount,
                "balance_after": t.balance_after,
                "description": t.description,
                "created_at": t.created_at.isoformat(),
            }
            for t in transactions
        ],
        "recent_bets": [
            {
                "id": str(b.id),
                "stake": b.stake,
                "odd": b.odd,
                "status": b.status,
                "profit_loss": b.profit_loss,
                "category": b.category,
                "notes": b.notes,
                "placed_at": b.placed_at.isoformat() if b.placed_at else None,
            }
            for b in bets
        ],
    }


@router.post("/bankroll/transaction")
async def add_transaction(
    type: str = Query(..., pattern="^(deposit|withdrawal|adjustment)$"),
    amount: float = Query(..., gt=0),
    description: Optional[str] = Query(None),
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Add a deposit, withdrawal, or adjustment to bankroll."""
    result = await db.execute(select(Bankroll).where(Bankroll.user_id == user_id))
    bankroll = result.scalar_one_or_none()
    if not bankroll:
        raise HTTPException(status_code=404, detail="Bankroll not found")

    if type == "withdrawal" and amount > bankroll.current_balance:
        raise HTTPException(status_code=400, detail="Insufficient balance")

    balance_before = bankroll.current_balance

    if type == "deposit":
        bankroll.current_balance += amount
        bankroll.total_deposits += amount
    elif type == "withdrawal":
        bankroll.current_balance -= amount
        bankroll.total_withdrawals += amount
    else:
        bankroll.current_balance += amount  # adjustment can be +/- 

    transaction = BankrollTransaction(
        bankroll_id=bankroll.id,
        type=type,
        amount=amount if type != "withdrawal" else -amount,
        balance_before=balance_before,
        balance_after=bankroll.current_balance,
        description=description,
    )
    db.add(transaction)
    await db.flush()

    return {
        "message": f"{type.capitalize()} of {amount} completed",
        "balance_before": balance_before,
        "balance_after": bankroll.current_balance,
        "transaction_id": str(transaction.id),
    }


@router.post("/bankroll/bet")
async def record_bet(
    match_id: uuid.UUID = Query(...),
    market: str = Query("1x2"),
    selection: str = Query("home"),
    stake: float = Query(..., gt=0),
    odd: float = Query(..., gt=1.0),
    bookmaker: Optional[str] = Query(None),
    notes: Optional[str] = Query(None),
    user_id: str = Depends(require_auth),
    db: AsyncSession = Depends(get_db),
):
    """Record a new bet."""
    result = await db.execute(select(Bankroll).where(Bankroll.user_id == user_id))
    bankroll = result.scalar_one_or_none()

    if bankroll and stake > bankroll.current_balance:
        raise HTTPException(status_code=400, detail="Insufficient balance")

    bet = BetRecord(
        user_id=uuid.UUID(user_id),
        bankroll_id=bankroll.id if bankroll else None,
        match_id=match_id,
        stake=stake,
        odd=odd,
        status="pending",
        bookmaker_used=bookmaker,
        notes=notes,
        placed_at=datetime.now(timezone.utc),
    )
    db.add(bet)

    if bankroll:
        bankroll.total_bets += 1
        bankroll.current_balance -= stake

        tx = BankrollTransaction(
            bankroll_id=bankroll.id,
            type="profit" if False else "withdrawal",
            amount=-stake,
            balance_before=bankroll.current_balance + stake,
            balance_after=bankroll.current_balance,
            description=f"Bet placed: {market}/{selection} @{odd}",
            bet_record_id=bet.id,
        )
        db.add(tx)

    await db.flush()

    return {
        "bet_id": str(bet.id),
        "stake": stake,
        "odd": odd,
        "potential_return": round(stake * odd, 2),
        "balance_remaining": bankroll.current_balance if bankroll else None,
    }
