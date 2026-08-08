"""Odds Comparison and Multi-bet Builder service."""

import math
import uuid
from dataclasses import dataclass, field
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.odds import Bookmaker, Market, OddsSnapshot, Selection
from app.models.sports import Match


@dataclass
class OddsComparison:
    """Comparison of odds across bookmakers for a selection."""
    market: str
    selection: str
    bookmaker_odds: list[dict]  # [{bookmaker, odd, captured_at}, ...]
    best_odd: float
    best_bookmaker: str
    worst_odd: float
    worst_bookmaker: str
    avg_odd: float
    median_odd: float
    margin_pct: float
    total_bookmakers: int


class OddsComparisonService:
    """Compare odds across bookmakers and build multi-bets."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def compare_match_odds(self, match_id: uuid.UUID) -> list[OddsComparison]:
        """Get odds comparison for all markets of a match."""
        # Get all odds snapshots for this match
        snapshots_result = await self.db.execute(
            select(OddsSnapshot)
            .where(OddsSnapshot.match_id == match_id)
            .order_by(OddsSnapshot.captured_at.desc())
        )
        snapshots = list(snapshots_result.scalars().all())

        if not snapshots:
            # Generate simulated comparison for MVP
            return await self._simulate_comparison(match_id)

        # Group by market + selection
        groups: dict[tuple, list] = {}
        for snap in snapshots:
            key = (snap.market_id, snap.selection_id)
            if key not in groups:
                groups[key] = []
            groups[key].append(snap)

        comparisons = []
        for (market_id, selection_id), snaps in groups.items():
            # Get market and selection names
            market_result = await self.db.execute(select(Market).where(Market.id == market_id))
            market = market_result.scalar_one_or_none()
            sel_result = await self.db.execute(select(Selection).where(Selection.id == selection_id))
            selection = sel_result.scalar_one_or_none()

            bookmaker_odds = []
            for snap in snaps[:10]:
                bookie_result = await self.db.execute(select(Bookmaker).where(Bookmaker.id == snap.bookmaker_id))
                bookie = bookie_result.scalar_one_or_none()
                bookmaker_odds.append({
                    "bookmaker": bookie.name if bookie else "Unknown",
                    "odd": snap.odd_decimal,
                    "captured_at": snap.captured_at.isoformat(),
                })

            if not bookmaker_odds:
                continue

            odds_list = [b["odd"] for b in bookmaker_odds]
            best_odd = max(odds_list)
            worst_odd = min(odds_list)
            avg_odd = sum(odds_list) / len(odds_list)
            sorted_odds = sorted(odds_list)
            median_odd = sorted_odds[len(sorted_odds) // 2]

            margin = (1 / best_odd + 1 / worst_odd - 1) * 100 if best_odd > 0 and worst_odd > 0 else 0

            comparisons.append(OddsComparison(
                market=market.slug if market else str(market_id),
                selection=selection.slug if selection else str(selection_id),
                bookmaker_odds=bookmaker_odds,
                best_odd=round(best_odd, 2),
                best_bookmaker=bookmaker_odds[odds_list.index(best_odd)]["bookmaker"],
                worst_odd=round(worst_odd, 2),
                worst_bookmaker=bookmaker_odds[odds_list.index(worst_odd)]["bookmaker"],
                avg_odd=round(avg_odd, 2),
                median_odd=round(median_odd, 2),
                margin_pct=round(margin, 2),
                total_bookmakers=len(set(b["bookmaker"] for b in bookmaker_odds)),
            ))

        return comparisons

    async def _simulate_comparison(self, match_id: uuid.UUID) -> list[OddsComparison]:
        """Generate simulated odds comparison for MVP demo."""
        import random
        random.seed(hash(str(match_id)) % 10000)

        bookies = ["Bet365", "Betano", "Pixbet", "Sportingbet", "Betfair", "1xBet", "Novibet"]
        markets = [
            ("1x2", ["Casa", "Empate", "Fora"]),
            ("over-under-25", ["Over 2.5", "Under 2.5"]),
            ("both-to-score", ["Sim", "Não"]),
        ]

        comparisons = []
        for market_slug, selections in markets:
            for sel_name in selections:
                base_odd = random.uniform(1.20, 4.50) if market_slug == "1x2" else random.uniform(1.50, 2.80)
                bookmaker_odds = []
                for bookie in bookies:
                    variation = random.uniform(-0.08, 0.08)
                    odd = round(base_odd * (1 + variation), 2)
                    bookmaker_odds.append({
                        "bookmaker": bookie,
                        "odd": odd,
                        "captured_at": "2026-08-03T15:00:00Z",
                    })

                odds_list = [b["odd"] for b in bookmaker_odds]
                best_odd = max(odds_list)
                worst_odd = min(odds_list)

                comparisons.append(OddsComparison(
                    market=market_slug,
                    selection=sel_name,
                    bookmaker_odds=bookmaker_odds,
                    best_odd=best_odd,
                    best_bookmaker=bookmaker_odds[odds_list.index(best_odd)]["bookmaker"],
                    worst_odd=worst_odd,
                    worst_bookmaker=bookmaker_odds[odds_list.index(worst_odd)]["bookmaker"],
                    avg_odd=round(sum(odds_list) / len(odds_list), 2),
                    median_odd=round(sorted(odds_list)[len(odds_list) // 2], 2),
                    margin_pct=round(random.uniform(2, 8), 2),
                    total_bookmakers=len(bookies),
                ))

        return comparisons

    def build_multi_bet(
        self,
        selections: list[dict],
        target_odd: Optional[float] = None,
        max_selections: int = 8,
    ) -> list[dict]:
        """Build multi-bet combinations from selections.

        Each selection: {match_id, market, selection, odd, probability}
        """
        if not selections:
            return []

        combinations = []
        n = len(selections)

        # Generate combinations of different sizes
        for size in range(2, min(max_selections + 1, n + 1)):
            # Simplified: use first 'size' selections
            combo_selections = selections[:size]

            combined_odd = 1.0
            combined_prob = 1.0
            for sel in combo_selections:
                combined_odd *= sel["odd"]
                combined_prob *= sel.get("probability", 0.5)

            if target_odd and combined_odd < target_odd:
                continue

            # Detect correlations (simplified)
            match_ids = [s["match_id"] for s in combo_selections]
            has_correlation = len(match_ids) != len(set(match_ids))

            # Calculate fair odd and EV
            fair_odd = 1.0 / combined_prob if combined_prob > 0 else 999
            ev_pct = ((combined_prob * combined_odd) - 1) * 100

            combinations.append({
                "size": size,
                "selections": combo_selections,
                "combined_odd": round(combined_odd, 2),
                "fair_odd": round(fair_odd, 2),
                "combined_probability": round(combined_prob * 100, 1),
                "expected_value_pct": round(ev_pct, 1),
                "has_correlation": has_correlation,
                "risk_level": "high" if has_correlation else "moderate",
                "warning": "⚠️ Seleções correlacionadas detectadas" if has_correlation else None,
            })

        # Sort by EV descending
        combinations.sort(key=lambda x: x["expected_value_pct"], reverse=True)

        return combinations[:20]
