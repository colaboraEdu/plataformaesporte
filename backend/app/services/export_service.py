"""Export service — CSV, JSON, and report generation."""

import csv
import io
import json
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analysis import Backtest, BacktestResult, Opportunity, Strategy
from app.models.sports import Match, Team


class ExportService:
    """Generate exports and reports."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def export_opportunities_csv(self, limit: int = 200) -> str:
        """Export opportunities as CSV."""
        result = await self.db.execute(
            select(Opportunity).order_by(Opportunity.betvision_score.desc()).limit(limit)
        )
        opportunities = result.scalars().all()

        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow([
            "Rank", "Score", "Match", "Market", "Selection", "Best Odd",
            "Model Prob", "Implied Prob", "EV %", "Confidence", "Risk Level",
            "Data Quality", "Explanation"
        ])

        for i, opp in enumerate(opportunities):
            # Get match teams
            match_result = await self.db.execute(select(Match).where(Match.id == opp.match_id))
            match = match_result.scalar_one_or_none()
            match_name = f"{match.home_team_id} vs {match.away_team_id}" if match else "N/A"

            writer.writerow([
                i + 1, opp.betvision_score, match_name, opp.market_id,
                opp.selection_id, opp.best_odd, opp.model_probability,
                opp.implied_probability, opp.expected_value, opp.confidence,
                opp.risk_level, opp.data_quality_score or "",
                opp.explanation_summary or ""
            ])

        return output.getvalue()

    async def export_backtest_report(self, backtest_id: str) -> dict:
        """Generate a backtest report as JSON."""
        result = await self.db.execute(
            select(Backtest).where(Backtest.id == backtest_id)
        )
        backtest = result.scalar_one_or_none()
        if not backtest:
            return {"error": "Backtest not found"}

        bt_result = backtest.results[-1] if backtest.results else None

        strategy_result = await self.db.execute(
            select(Strategy).where(Strategy.id == backtest.strategy_id)
        )
        strategy = strategy_result.scalar_one_or_none()

        return {
            "report_type": "backtest",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "strategy": {
                "name": strategy.name if strategy else "N/A",
                "id": str(backtest.strategy_id),
            },
            "configuration": {
                "start_date": backtest.start_date.isoformat(),
                "end_date": backtest.end_date.isoformat(),
                "initial_bankroll": backtest.initial_bankroll,
                "stake_type": backtest.stake_type,
                "stake_value": backtest.stake_value,
            },
            "results": {
                "total_entries": bt_result.total_entries if bt_result else 0,
                "wins": bt_result.wins if bt_result else 0,
                "losses": bt_result.losses if bt_result else 0,
                "voids": bt_result.voids if bt_result else 0,
                "hit_rate": bt_result.hit_rate if bt_result else 0,
                "profit_loss": bt_result.profit_loss if bt_result else 0,
                "roi_pct": bt_result.roi_pct if bt_result else 0,
                "yield_pct": bt_result.yield_pct if bt_result else 0,
                "final_bankroll": bt_result.final_bankroll if bt_result else backtest.initial_bankroll,
                "max_drawdown_pct": bt_result.max_drawdown_pct if bt_result else 0,
                "max_losing_streak": bt_result.max_losing_streak if bt_result else 0,
                "sharpe_ratio": bt_result.sharpe_ratio if bt_result else None,
            } if bt_result else None,
        }

    async def export_performance_summary(self, user_id: str) -> dict:
        """Generate user performance summary report."""
        from app.models.bankroll import Bankroll, BetRecord

        bankroll_result = await self.db.execute(
            select(Bankroll).where(Bankroll.user_id == user_id)
        )
        bankroll = bankroll_result.scalar_one_or_none()

        bets_result = await self.db.execute(
            select(BetRecord)
            .where(BetRecord.user_id == user_id)
            .order_by(BetRecord.created_at.desc())
            .limit(200)
        )
        bets = list(bets_result.scalars().all())

        total_bets = len(bets)
        won = len([b for b in bets if b.status == "won"])
        lost = len([b for b in bets if b.status == "lost"])
        pending = len([b for b in bets if b.status == "pending"])
        total_staked = sum(b.stake for b in bets)
        total_returned = sum((b.profit_loss or 0) for b in bets)

        return {
            "report_type": "performance",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "summary": {
                "total_bets": total_bets,
                "won": won,
                "lost": lost,
                "pending": pending,
                "hit_rate": round(won / (won + lost) * 100, 1) if (won + lost) > 0 else 0,
                "total_staked": round(total_staked, 2),
                "total_returned": round(total_returned, 2),
                "roi_pct": round((total_returned - total_staked) / total_staked * 100, 1) if total_staked > 0 else 0,
            },
            "bankroll": {
                "current_balance": bankroll.current_balance if bankroll else 0,
                "total_deposits": bankroll.total_deposits if bankroll else 0,
                "total_withdrawals": bankroll.total_withdrawals if bankroll else 0,
            } if bankroll else None,
        }
