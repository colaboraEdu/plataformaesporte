"""Automated data ingestion pipeline for odds and match data."""

import asyncio
from datetime import datetime, timezone
from typing import Optional

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.models.sports import Match, Team, Competition, Season
from app.models.odds import OddsSnapshot, Bookmaker, Market, Selection

settings = get_settings()


class DataPipeline:
    """Ingest data from external providers."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def ingest_odds_from_provider(self, provider_api_key: Optional[str] = None) -> dict:
        """Ingest odds from The Odds API or similar provider.

        MVP: Uses simulated data. Production: real API integration.
        """
        stats = {"matches_updated": 0, "odds_created": 0, "errors": 0}

        try:
            # Get scheduled matches
            matches_result = await self.db.execute(
                select(Match).where(Match.status.in_(["scheduled", "live"])).limit(50)
            )
            matches = list(matches_result.scalars().all())

            # Get bookmakers and markets
            bookies_result = await self.db.execute(select(Bookmaker).where(Bookmaker.is_active == True))
            bookmakers = list(bookies_result.scalars().all())

            markets_result = await self.db.execute(select(Market).where(Market.is_active == True))
            markets = list(markets_result.scalars().all())

            import random
            random.seed(datetime.now(timezone.utc).hour)

            for match in matches:
                for market in markets[:3]:  # Top 3 markets
                    sel_result = await self.db.execute(
                        select(Selection).where(Selection.market_id == market.id)
                    )
                    selections = list(sel_result.scalars().all())

                    for selection in selections[:3]:
                        base_odd = random.uniform(1.30, 5.00)
                        for bookmaker in bookmakers[:5]:
                            odd = round(base_odd * random.uniform(0.94, 1.06), 2)
                            snapshot = OddsSnapshot(
                                match_id=match.id,
                                market_id=market.id,
                                selection_id=selection.id,
                                bookmaker_id=bookmaker.id,
                                odd_decimal=odd,
                                captured_at=datetime.now(timezone.utc),
                            )
                            self.db.add(snapshot)
                            stats["odds_created"] += 1

                stats["matches_updated"] += 1

            await self.db.flush()
        except Exception as e:
            stats["errors"] += 1
            print(f"[Pipeline Error] {e}")

        return stats

    async def detect_anomalies(self) -> list[dict]:
        """Detect anomalies in odds data."""
        anomalies = []

        try:
            from sqlalchemy import func

            # Check for sudden odds changes
            recent_result = await self.db.execute(
                select(OddsSnapshot)
                .order_by(OddsSnapshot.captured_at.desc())
                .limit(100)
            )
            recent_odds = list(recent_result.scalars().all())

            if len(recent_odds) < 10:
                return anomalies

            # Simple anomaly: odds outside 3 standard deviations
            odds_values = [o.odd_decimal for o in recent_odds]
            mean = sum(odds_values) / len(odds_values)
            variance = sum((x - mean) ** 2 for x in odds_values) / len(odds_values)
            std_dev = variance ** 0.5

            for odd in recent_odds:
                if abs(odd.odd_decimal - mean) > 3 * std_dev:
                    anomalies.append({
                        "type": "odd_outlier",
                        "odd_id": str(odd.id),
                        "value": odd.odd_decimal,
                        "expected_range": f"{mean - 3*std_dev:.2f} - {mean + 3*std_dev:.2f}",
                        "captured_at": odd.captured_at.isoformat(),
                    })

        except Exception as e:
            anomalies.append({"type": "error", "message": str(e)})

        return anomalies

    async def check_data_quality(self) -> dict:
        """Check data quality metrics."""
        from sqlalchemy import func

        quality = {}

        # Check for missing odds
        matches_count = (await self.db.execute(select(func.count(Match.id)))).scalar() or 0
        odds_count = (await self.db.execute(select(func.count(OddsSnapshot.id)))).scalar() or 0

        quality["matches_total"] = matches_count
        quality["odds_total"] = odds_count
        quality["odds_per_match"] = round(odds_count / matches_count, 1) if matches_count > 0 else 0

        # Check data freshness
        latest_odd = await self.db.execute(
            select(OddsSnapshot.captured_at).order_by(OddsSnapshot.captured_at.desc()).limit(1)
        )
        latest_time = latest_odd.scalar_one_or_none()
        if latest_time:
            freshness = (datetime.now(timezone.utc) - latest_time).total_seconds() / 60
            quality["data_freshness_minutes"] = round(freshness, 1)
            quality["is_fresh"] = freshness < 60  # Less than 1 hour old
        else:
            quality["data_freshness_minutes"] = None
            quality["is_fresh"] = False

        return quality
