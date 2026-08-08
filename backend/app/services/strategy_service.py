"""Strategy and Backtesting service."""

import math
import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import and_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.analysis import Backtest, BacktestResult, Strategy, StrategyRule
from app.models.sports import Match, Team, Season, Competition, MatchStatistic
from app.models.odds import OddsSnapshot, Market, Selection


class StrategyService:
    """CRUD and execution for user strategies."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_strategy(self, user_id: uuid.UUID, name: str, description: Optional[str], rules: list[dict]) -> Strategy:
        strategy = Strategy(user_id=user_id, name=name, description=description)
        self.db.add(strategy)
        await self.db.flush()

        for i, rule_data in enumerate(rules):
            rule = StrategyRule(
                strategy_id=strategy.id,
                field=rule_data["field"],
                operator=rule_data["operator"],
                value=str(rule_data["value"]),
                logic_operator=rule_data.get("logic_operator", "AND"),
                sort_order=i,
            )
            self.db.add(rule)

        await self.db.flush()
        return strategy

    async def list_strategies(self, user_id: uuid.UUID) -> list[Strategy]:
        result = await self.db.execute(
            select(Strategy)
            .where(Strategy.user_id == user_id)
            .order_by(Strategy.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_strategy(self, strategy_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Strategy]:
        result = await self.db.execute(
            select(Strategy).where(
                Strategy.id == strategy_id,
                Strategy.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def toggle_strategy(self, strategy_id: uuid.UUID, user_id: uuid.UUID, active: bool) -> Optional[Strategy]:
        strategy = await self.get_strategy(strategy_id, user_id)
        if strategy:
            strategy.is_active = active
            await self.db.flush()
        return strategy

    async def delete_strategy(self, strategy_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        strategy = await self.get_strategy(strategy_id, user_id)
        if strategy:
            await self.db.delete(strategy)
            await self.db.flush()
            return True
        return False

    # ── Backtesting ──────────────────────────────────────────────────────

    async def run_backtest(
        self,
        strategy_id: uuid.UUID,
        user_id: uuid.UUID,
        start_date: datetime,
        end_date: datetime,
        initial_bankroll: float,
        stake_type: str,
        stake_value: float,
        odds_min: Optional[float] = None,
        odds_max: Optional[float] = None,
    ) -> Backtest:
        """Run a backtest for a strategy and store results."""
        strategy = await self.get_strategy(strategy_id, user_id)
        if not strategy:
            raise ValueError("Strategy not found")

        backtest = Backtest(
            strategy_id=strategy_id,
            start_date=start_date,
            end_date=end_date,
            initial_bankroll=initial_bankroll,
            stake_type=stake_type,
            stake_value=stake_value,
            odds_min=odds_min,
            odds_max=odds_max,
            status="running",
            started_at=datetime.now(timezone.utc),
        )
        self.db.add(backtest)
        await self.db.flush()

        # Simulate backtest (MVP: simplified, uses existing odds data)
        result = await self._simulate_backtest(backtest, strategy)
        self.db.add(result)

        backtest.status = "completed"
        backtest.completed_at = datetime.now(timezone.utc)

        # Update strategy performance
        strategy.total_entries += result.total_entries
        strategy.correct_entries += result.wins
        if result.total_entries > 0:
            strategy.roi_pct = result.roi_pct
            strategy.yield_pct = result.yield_pct

        await self.db.flush()
        return backtest

    async def _simulate_backtest(self, backtest: Backtest, strategy: Strategy) -> BacktestResult:
        """Simplified backtest simulation using historical odds."""
        # Get matches in date range
        matches_result = await self.db.execute(
            select(Match).where(
                Match.kickoff_time >= backtest.start_date,
                Match.kickoff_time <= backtest.end_date,
                Match.status == "finished",
            ).limit(200)
        )
        matches = list(matches_result.scalars().all())

        if not matches:
            return BacktestResult(
                backtest_id=backtest.id,
                total_entries=0,
                wins=0,
                losses=0,
                voids=0,
                hit_rate=0,
                profit_loss=0,
                roi_pct=0,
                yield_pct=0,
                final_bankroll=backtest.initial_bankroll,
                max_drawdown_pct=0,
                max_losing_streak=0,
            )

        bankroll = backtest.initial_bankroll
        peak = bankroll
        max_drawdown = 0
        current_losing_streak = 0
        max_losing_streak = 0
        total_bets = 0
        wins = 0
        losses = 0
        voids = 0
        total_profit = 0
        total_staked = 0

        # Simplified: for each match, simulate a bet on home win at average odds
        for match in matches[:100]:  # Limit to 100 matches
            odds_result = await self.db.execute(
                select(OddsSnapshot).where(
                    OddsSnapshot.match_id == match.id,
                    OddsSnapshot.is_opening == True,
                ).limit(1)
            )
            odd_snapshot = odds_result.scalar_one_or_none()

            if not odd_snapshot:
                continue

            odd = odd_snapshot.odd_decimal
            if backtest.odds_min and odd < backtest.odds_min:
                continue
            if backtest.odds_max and odd > backtest.odds_max:
                continue

            # Calculate stake
            if backtest.stake_type == "fixed":
                stake = backtest.stake_value
            elif backtest.stake_type == "percentage":
                stake = bankroll * (backtest.stake_value / 100)
            else:
                stake = backtest.stake_value

            stake = min(stake, bankroll)
            if stake <= 0:
                continue

            total_staked += stake
            total_bets += 1

            # Determine outcome
            if match.home_score is None or match.away_score is None:
                voids += 1
                continue

            if match.home_score > match.away_score:
                profit = stake * (odd - 1)
                bankroll += profit
                total_profit += profit
                wins += 1
                current_losing_streak = 0
            else:
                bankroll -= stake
                total_profit -= stake
                losses += 1
                current_losing_streak += 1
                max_losing_streak = max(max_losing_streak, current_losing_streak)

            # Track drawdown
            if bankroll > peak:
                peak = bankroll
            drawdown = (peak - bankroll) / peak if peak > 0 else 0
            max_drawdown = max(max_drawdown, drawdown)

        # Calculate final metrics
        roi = (total_profit / total_staked * 100) if total_staked > 0 else 0
        hit_rate = (wins / total_bets * 100) if total_bets > 0 else 0
        yield_pct = (total_profit / backtest.initial_bankroll * 100) if backtest.initial_bankroll > 0 else 0

        return BacktestResult(
            backtest_id=backtest.id,
            total_entries=total_bets,
            wins=wins,
            losses=losses,
            voids=voids,
            hit_rate=round(hit_rate, 2),
            profit_loss=round(total_profit, 2),
            roi_pct=round(roi, 2),
            yield_pct=round(yield_pct, 2),
            final_bankroll=round(bankroll, 2),
            max_drawdown_pct=round(max_drawdown * 100, 2),
            max_losing_streak=max_losing_streak,
        )

    async def list_backtests(self, strategy_id: uuid.UUID) -> list[Backtest]:
        result = await self.db.execute(
            select(Backtest)
            .where(Backtest.strategy_id == strategy_id)
            .order_by(Backtest.created_at.desc())
        )
        return list(result.scalars().all())

    async def get_backtest(self, backtest_id: uuid.UUID) -> Optional[Backtest]:
        result = await self.db.execute(
            select(Backtest).where(Backtest.id == backtest_id)
        )
        return result.scalar_one_or_none()

    # ── History ──────────────────────────────────────────────────────────

    async def get_prediction_history(
        self,
        user_id: Optional[uuid.UUID] = None,
        match_id: Optional[uuid.UUID] = None,
        limit: int = 50,
    ) -> list[dict]:
        """Get historical predictions/opportunities with outcomes."""
        from app.models.analysis import Opportunity

        query = select(Opportunity).order_by(Opportunity.generated_at.desc()).limit(limit)
        if match_id:
            query = query.where(Opportunity.match_id == match_id)

        result = await self.db.execute(query)
        opportunities = list(result.scalars().all())

        history = []
        for opp in opportunities:
            match_result = await self.db.execute(
                select(Match).where(Match.id == opp.match_id)
            )
            match = match_result.scalar_one_or_none()

            history.append({
                "id": str(opp.id),
                "match_id": str(opp.match_id),
                "generated_at": opp.generated_at.isoformat() if opp.generated_at else None,
                "market": opp.market_id,
                "selection": opp.selection_id,
                "betvision_score": opp.betvision_score,
                "model_probability": opp.model_probability,
                "best_odd": opp.best_odd,
                "expected_value_pct": opp.expected_value,
                "was_correct": opp.was_correct,
                "match_status": match.status if match else None,
                "home_score": match.home_score if match else None,
                "away_score": match.away_score if match else None,
            })

        return history
