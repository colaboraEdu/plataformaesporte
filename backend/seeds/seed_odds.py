"""Seed realistic odds data for existing matches."""

import asyncio
import random
import sys
from datetime import datetime, timezone, timedelta

sys.path.insert(0, ".")

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings
from app.models.sports import Match
from app.models.odds import Bookmaker, Market, OddsSnapshot, Selection

settings = get_settings()


async def seed_odds():
    """Generate realistic odds for all scheduled matches."""
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession)

    async with async_session() as db:
        # Get bookmakers
        bookies_result = await db.execute(select(Bookmaker))
        bookmakers = list(bookies_result.scalars().all())

        # Get markets with selections
        markets_result = await db.execute(select(Market))
        markets = list(markets_result.scalars().all())

        for market in markets:
            sel_result = await db.execute(
                select(Selection).where(Selection.market_id == market.id)
            )
            market._selections = list(sel_result.scalars().all())

        # Get scheduled matches
        matches_result = await db.execute(select(Match))
        matches = list(matches_result.scalars().all())

        # Check if odds already exist
        existing = await db.execute(select(OddsSnapshot).limit(1))
        if existing.scalar_one_or_none():
            print("  ⏭️  Odds already exist, skipping")
            await engine.dispose()
            return

        random.seed(42)
        total_odds = 0

        for match in matches:
            for market in markets:
                selections = getattr(market, '_selections', [])

                # Generate realistic base odds based on market type
                if market.slug == "1x2":
                    # Home favored slightly (home advantage)
                    home_odd = round(random.uniform(1.40, 3.50), 2)
                    draw_odd = round(random.uniform(2.80, 5.00), 2)
                    away_odd = round(random.uniform(2.50, 6.00), 2)
                    odds_list = [home_odd, draw_odd, away_odd]
                elif market.slug in ("over-under-05", "over-under-15", "over-under-25", "over-under-35"):
                    base = random.uniform(1.50, 2.50)
                    odds_list = [round(base, 2), round(3.20 / base, 2)]
                elif market.slug == "both-to-score":
                    base = random.uniform(1.60, 2.20)
                    odds_list = [round(base, 2), round(3.00 / base, 2)]
                else:
                    base = random.uniform(1.70, 2.30)
                    odds_list = [round(base, 2), round(3.50 / base, 2)]

                # For each selection, create odds across bookmakers
                for sel_idx, selection in enumerate(selections[:len(odds_list)]):
                    base_odd = odds_list[sel_idx]

                    for bookmaker in bookmakers:
                        # Add bookmaker-specific variation
                        variation = random.uniform(-0.06, 0.06)
                        odd = round(base_odd * (1 + variation), 2)

                        # Opening odds (4 hours before match)
                        opening_time = match.kickoff_time - timedelta(hours=random.randint(24, 72))
                        if opening_time > datetime.now(timezone.utc):
                            opening_time = datetime.now(timezone.utc) - timedelta(hours=random.randint(1, 48))

                        snapshot = OddsSnapshot(
                            match_id=match.id,
                            market_id=market.id,
                            selection_id=selection.id,
                            bookmaker_id=bookmaker.id,
                            odd_decimal=odd,
                            captured_at=opening_time,
                            is_opening=True,
                        )
                        db.add(snapshot)
                        total_odds += 1

                        # Current odds (now)
                        current_variation = random.uniform(-0.08, 0.08)
                        current_odd = round(base_odd * (1 + current_variation), 2)
                        current_snapshot = OddsSnapshot(
                            match_id=match.id,
                            market_id=market.id,
                            selection_id=selection.id,
                            bookmaker_id=bookmaker.id,
                            odd_decimal=current_odd,
                            captured_at=datetime.now(timezone.utc),
                            is_opening=False,
                        )
                        db.add(current_snapshot)
                        total_odds += 1

        await db.commit()
        print(f"  ✅ {total_odds} odds snapshots seeded across {len(bookmakers)} bookmakers")

    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(seed_odds())
