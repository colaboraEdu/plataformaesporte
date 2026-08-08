"""Database seed script — populates initial data.

Usage:
    python -m seeds.run
"""

import asyncio
import sys
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Add backend to path
sys.path.insert(0, ".")

from app.core.config import get_settings
from app.core.database import Base
from app.core.security import get_password_hash
from app.models.user import Permission, Role, User
from app.models.subscription import Plan
from app.models.sports import (
    Competition,
    Country,
    Match,
    MatchStatistic,
    Player,
    Season,
    Stadium,
    Team,
    TeamStatistic,
)
from app.models.odds import Bookmaker, Market, OddsSnapshot, Selection

settings = get_settings()


async def seed_roles(db: AsyncSession):
    """Create default roles."""
    roles = [
        {"name": "visitor", "description": "Unregistered visitor", "level": 0},
        {"name": "free", "description": "Free tier user", "level": 1},
        {"name": "premium", "description": "Premium subscriber", "level": 2},
        {"name": "analyst", "description": "Content analyst", "level": 3},
        {"name": "admin", "description": "System administrator", "level": 4},
    ]

    for role_data in roles:
        existing = await db.execute(select(Role).where(Role.name == role_data["name"]))
        if not existing.scalar_one_or_none():
            db.add(Role(**role_data))

    await db.flush()
    print("  ✅ Roles seeded")


async def seed_permissions(db: AsyncSession):
    """Create default permissions."""
    permissions = [
        # Matches
        {"name": "read:matches", "resource": "matches", "action": "read", "description": "View matches"},
        {"name": "write:matches", "resource": "matches", "action": "write", "description": "Manage matches"},
        # Predictions
        {"name": "read:predictions", "resource": "predictions", "action": "read", "description": "View predictions"},
        {"name": "write:predictions", "resource": "predictions", "action": "write", "description": "Manage predictions"},
        # Opportunities
        {"name": "read:opportunities", "resource": "opportunities", "action": "read", "description": "View opportunities"},
        # Strategies
        {"name": "read:strategies", "resource": "strategies", "action": "read", "description": "View strategies"},
        {"name": "write:strategies", "resource": "strategies", "action": "write", "description": "Create/edit strategies"},
        {"name": "delete:strategies", "resource": "strategies", "action": "delete", "description": "Delete strategies"},
        # Backtesting
        {"name": "read:backtesting", "resource": "backtesting", "action": "read", "description": "Run backtests"},
        # Bankroll
        {"name": "read:bankroll", "resource": "bankroll", "action": "read", "description": "View bankroll"},
        {"name": "write:bankroll", "resource": "bankroll", "action": "write", "description": "Manage bankroll"},
        # API Access
        {"name": "read:api", "resource": "api", "action": "read", "description": "API access"},
        # Admin
        {"name": "admin:users", "resource": "users", "action": "admin", "description": "Manage users"},
        {"name": "admin:system", "resource": "system", "action": "admin", "description": "System administration"},
        {"name": "admin:models", "resource": "models", "action": "admin", "description": "Manage ML models"},
    ]

    for perm_data in permissions:
        existing = await db.execute(select(Permission).where(Permission.name == perm_data["name"]))
        if not existing.scalar_one_or_none():
            db.add(Permission(**perm_data))

    await db.flush()
    print("  ✅ Permissions seeded")


async def seed_plans(db: AsyncSession):
    """Create default subscription plans."""
    plans = [
        {
            "name": "Free",
            "slug": "free",
            "description": "Acesso básico com limites",
            "price_monthly": 0.0,
            "price_yearly": 0.0,
            "currency": "BRL",
            "max_favorites": 5,
            "max_strategies": 2,
            "max_alerts": 3,
            "max_backtests_per_day": 1,
            "has_advanced_filters": False,
            "has_ev_calculation": False,
            "has_odds_comparison": False,
            "has_api_access": False,
            "has_backtesting": False,
            "has_bankroll": False,
            "has_hermes_agent": False,
            "has_export": False,
            "sort_order": 0,
        },
        {
            "name": "Premium Mensal",
            "slug": "premium-monthly",
            "description": "Acesso completo com análises avançadas",
            "price_monthly": 49.90,
            "price_yearly": None,
            "currency": "BRL",
            "max_favorites": 100,
            "max_strategies": 50,
            "max_alerts": 50,
            "max_backtests_per_day": 20,
            "has_advanced_filters": True,
            "has_ev_calculation": True,
            "has_odds_comparison": True,
            "has_api_access": True,
            "has_backtesting": True,
            "has_bankroll": True,
            "has_hermes_agent": True,
            "has_export": True,
            "sort_order": 1,
        },
        {
            "name": "Premium Anual",
            "slug": "premium-yearly",
            "description": "Premium com desconto anual",
            "price_monthly": 39.90,
            "price_yearly": 478.80,
            "currency": "BRL",
            "max_favorites": 200,
            "max_strategies": 100,
            "max_alerts": 100,
            "max_backtests_per_day": 50,
            "has_advanced_filters": True,
            "has_ev_calculation": True,
            "has_odds_comparison": True,
            "has_api_access": True,
            "has_backtesting": True,
            "has_bankroll": True,
            "has_hermes_agent": True,
            "has_export": True,
            "sort_order": 2,
        },
        {
            "name": "Enterprise",
            "slug": "enterprise",
            "description": "Para equipes e consultorias",
            "price_monthly": 199.90,
            "price_yearly": 1919.00,
            "currency": "BRL",
            "max_favorites": 9999,
            "max_strategies": 9999,
            "max_alerts": 9999,
            "max_backtests_per_day": 9999,
            "has_advanced_filters": True,
            "has_ev_calculation": True,
            "has_odds_comparison": True,
            "has_api_access": True,
            "has_backtesting": True,
            "has_bankroll": True,
            "has_hermes_agent": True,
            "has_export": True,
            "sort_order": 3,
        },
    ]

    for plan_data in plans:
        existing = await db.execute(select(Plan).where(Plan.slug == plan_data["slug"]))
        if not existing.scalar_one_or_none():
            db.add(Plan(**plan_data))

    await db.flush()
    print("  ✅ Plans seeded")


async def seed_countries(db: AsyncSession):
    """Create countries with active football leagues."""
    countries = [
        {"name": "Brasil", "code": "BRA", "code_2": "BR", "continent": "South America"},
        {"name": "Argentina", "code": "ARG", "code_2": "AR", "continent": "South America"},
        {"name": "Uruguay", "code": "URY", "code_2": "UY", "continent": "South America"},
        {"name": "England", "code": "GBR", "code_2": "GB", "continent": "Europe"},
        {"name": "Spain", "code": "ESP", "code_2": "ES", "continent": "Europe"},
        {"name": "Italy", "code": "ITA", "code_2": "IT", "continent": "Europe"},
        {"name": "Germany", "code": "DEU", "code_2": "DE", "continent": "Europe"},
        {"name": "France", "code": "FRA", "code_2": "FR", "continent": "Europe"},
        {"name": "Portugal", "code": "PRT", "code_2": "PT", "continent": "Europe"},
        {"name": "Netherlands", "code": "NLD", "code_2": "NL", "continent": "Europe"},
    ]

    country_map = {}
    for c_data in countries:
        existing = await db.execute(select(Country).where(Country.code == c_data["code"]))
        country = existing.scalar_one_or_none()
        if not country:
            country = Country(**c_data)
            db.add(country)
            await db.flush()
        country_map[c_data["code"]] = country

    await db.flush()
    print(f"  ✅ {len(countries)} countries seeded")
    return country_map


async def seed_competitions(db: AsyncSession, country_map: dict):
    """Create competitions."""
    competitions = [
        {"name": "Campeonato Brasileiro Série A", "short_name": "Brasileirão", "slug": "brasileirao-serie-a", "country_code": "BRA", "division": 1, "has_full_stats": True, "has_odds": True, "priority": 100},
        {"name": "Campeonato Brasileiro Série B", "short_name": "Série B", "slug": "brasileirao-serie-b", "country_code": "BRA", "division": 2, "has_full_stats": True, "has_odds": True, "priority": 60},
        {"name": "Copa do Brasil", "short_name": "Copa do Brasil", "slug": "copa-do-brasil", "country_code": "BRA", "type": "cup", "has_odds": True, "priority": 80},
        {"name": "Premier League", "short_name": "Premier League", "slug": "premier-league", "country_code": "GBR", "division": 1, "has_full_stats": True, "has_odds": True, "priority": 100},
        {"name": "La Liga", "short_name": "La Liga", "slug": "la-liga", "country_code": "ESP", "division": 1, "has_full_stats": True, "has_odds": True, "priority": 100},
        {"name": "Serie A", "short_name": "Serie A", "slug": "serie-a-italia", "country_code": "ITA", "division": 1, "has_full_stats": True, "has_odds": True, "priority": 100},
        {"name": "Bundesliga", "short_name": "Bundesliga", "slug": "bundesliga", "country_code": "DEU", "division": 1, "has_full_stats": True, "has_odds": True, "priority": 100},
        {"name": "Ligue 1", "short_name": "Ligue 1", "slug": "ligue-1", "country_code": "FRA", "division": 1, "has_full_stats": True, "has_odds": True, "priority": 90},
        {"name": "Primeira Liga", "short_name": "Liga Portugal", "slug": "primeira-liga", "country_code": "PRT", "division": 1, "has_odds": True, "priority": 80},
        {"name": "Eredivisie", "short_name": "Eredivisie", "slug": "eredivisie", "country_code": "NLD", "division": 1, "has_odds": True, "priority": 75},
        {"name": "Copa Libertadores", "short_name": "Libertadores", "slug": "copa-libertadores", "country_code": "BRA", "type": "continental", "has_odds": True, "priority": 95},
        {"name": "UEFA Champions League", "short_name": "Champions", "slug": "champions-league", "country_code": "GBR", "type": "continental", "has_full_stats": True, "has_odds": True, "priority": 100},
    ]

    comp_map = {}
    for comp_data in competitions:
        country_code = comp_data.pop("country_code")
        country = country_map.get(country_code)
        if not country:
            continue

        existing = await db.execute(
            select(Competition).where(Competition.slug == comp_data["slug"])
        )
        competition = existing.scalar_one_or_none()
        if not competition:
            competition = Competition(country_id=country.id, **comp_data)
            db.add(competition)
            await db.flush()

            # Create current season
            season = Season(
                competition_id=competition.id,
                name="2025",
                start_date=date(2025, 1, 1),
                end_date=date(2025, 12, 31),
                is_current=True,
            )
            db.add(season)

        comp_map[comp_data["slug"]] = competition

    await db.flush()
    print(f"  ✅ {len(competitions)} competitions seeded")
    return comp_map


async def seed_teams(db: AsyncSession, country_map: dict):
    """Create Brazilian and some European teams."""
    teams_data = [
        # Brazil
        {"name": "Flamengo", "slug": "flamengo", "country_code": "BRA"},
        {"name": "Palmeiras", "slug": "palmeiras", "country_code": "BRA"},
        {"name": "São Paulo", "slug": "sao-paulo", "country_code": "BRA"},
        {"name": "Corinthians", "slug": "corinthians", "country_code": "BRA"},
        {"name": "Santos", "slug": "santos", "country_code": "BRA"},
        {"name": "Grêmio", "slug": "gremio", "country_code": "BRA"},
        {"name": "Internacional", "slug": "internacional", "country_code": "BRA"},
        {"name": "Atlético Mineiro", "slug": "atletico-mg", "country_code": "BRA"},
        {"name": "Fluminense", "slug": "fluminense", "country_code": "BRA"},
        {"name": "Botafogo", "slug": "botafogo", "country_code": "BRA"},
        {"name": "Cruzeiro", "slug": "cruzeiro", "country_code": "BRA"},
        {"name": "Vasco da Gama", "slug": "vasco", "country_code": "BRA"},
        {"name": "Fortaleza", "slug": "fortaleza", "country_code": "BRA"},
        {"name": "Bahia", "slug": "bahia", "country_code": "BRA"},
        {"name": "Athletico Paranaense", "slug": "athletico-pr", "country_code": "BRA"},
        {"name": "Red Bull Bragantino", "slug": "bragantino", "country_code": "BRA"},
        # Europe
        {"name": "Manchester City", "slug": "manchester-city", "country_code": "GBR"},
        {"name": "Arsenal", "slug": "arsenal", "country_code": "GBR"},
        {"name": "Liverpool", "slug": "liverpool", "country_code": "GBR"},
        {"name": "Chelsea", "slug": "chelsea", "country_code": "GBR"},
        {"name": "Manchester United", "slug": "manchester-united", "country_code": "GBR"},
        {"name": "Real Madrid", "slug": "real-madrid", "country_code": "ESP"},
        {"name": "Barcelona", "slug": "barcelona", "country_code": "ESP"},
        {"name": "Atlético de Madrid", "slug": "atletico-madrid", "country_code": "ESP"},
        {"name": "Inter de Milão", "slug": "inter-milan", "country_code": "ITA"},
        {"name": "Milan", "slug": "milan", "country_code": "ITA"},
        {"name": "Juventus", "slug": "juventus", "country_code": "ITA"},
        {"name": "Bayern de Munique", "slug": "bayern", "country_code": "DEU"},
        {"name": "Borussia Dortmund", "slug": "dortmund", "country_code": "DEU"},
        {"name": "PSG", "slug": "psg", "country_code": "FRA"},
        {"name": "Benfica", "slug": "benfica", "country_code": "PRT"},
        {"name": "Porto", "slug": "porto", "country_code": "PRT"},
        {"name": "Ajax", "slug": "ajax", "country_code": "NLD"},
        {"name": "Boca Juniors", "slug": "boca-juniors", "country_code": "ARG"},
        {"name": "River Plate", "slug": "river-plate", "country_code": "ARG"},
    ]

    team_map = {}
    for t_data in teams_data:
        country_code = t_data.pop("country_code")
        country = country_map.get(country_code)
        if not country:
            continue

        existing = await db.execute(select(Team).where(Team.slug == t_data["slug"]))
        team = existing.scalar_one_or_none()
        if not team:
            team = Team(country_id=country.id, **t_data)
            db.add(team)
            await db.flush()
        team_map[t_data["slug"]] = team

    await db.flush()
    print(f"  ✅ {len(teams_data)} teams seeded")
    return team_map


async def seed_markets(db: AsyncSession):
    """Create standard betting markets."""
    markets = [
        # Result
        {"name": "Resultado Final (1X2)", "slug": "1x2", "category": "result"},
        {"name": "Dupla Chance", "slug": "double-chance", "category": "result"},
        {"name": "Empate Anula", "slug": "draw-no-bet", "category": "result"},
        # Goals
        {"name": "Over/Under 0.5", "slug": "over-under-05", "category": "goals"},
        {"name": "Over/Under 1.5", "slug": "over-under-15", "category": "goals"},
        {"name": "Over/Under 2.5", "slug": "over-under-25", "category": "goals"},
        {"name": "Over/Under 3.5", "slug": "over-under-35", "category": "goals"},
        {"name": "Ambas Marcam", "slug": "both-to-score", "category": "goals"},
        {"name": "Ambas Não Marcam", "slug": "both-not-to-score", "category": "goals"},
        # Corners
        {"name": "Total de Escanteios Over/Under 9.5", "slug": "corners-over-under-95", "category": "corners"},
        # Cards
        {"name": "Total de Cartões Over/Under 4.5", "slug": "cards-over-under-45", "category": "cards"},
    ]

    market_map = {}
    for m_data in markets:
        existing = await db.execute(select(Market).where(Market.slug == m_data["slug"]))
        market = existing.scalar_one_or_none()
        if not market:
            market = Market(**m_data)
            db.add(market)
            await db.flush()

            # Create standard selections
            selections = []
            if m_data["slug"] == "1x2":
                selections = [
                    {"name": "Casa", "slug": "home", "sort_order": 1},
                    {"name": "Empate", "slug": "draw", "sort_order": 2},
                    {"name": "Fora", "slug": "away", "sort_order": 3},
                ]
            elif m_data["slug"] == "double-chance":
                selections = [
                    {"name": "Casa ou Empate", "slug": "1x", "sort_order": 1},
                    {"name": "Casa ou Fora", "slug": "12", "sort_order": 2},
                    {"name": "Empate ou Fora", "slug": "x2", "sort_order": 3},
                ]
            elif m_data["slug"] in ("over-under-05", "over-under-15", "over-under-25", "over-under-35"):
                selections = [
                    {"name": "Over", "slug": "over", "sort_order": 1},
                    {"name": "Under", "slug": "under", "sort_order": 2},
                ]
            elif m_data["slug"] in ("both-to-score",):
                selections = [
                    {"name": "Sim", "slug": "yes", "sort_order": 1},
                    {"name": "Não", "slug": "no", "sort_order": 2},
                ]
            elif m_data["slug"] in ("corners-over-under-95", "cards-over-under-45"):
                selections = [
                    {"name": "Over", "slug": "over", "sort_order": 1},
                    {"name": "Under", "slug": "under", "sort_order": 2},
                ]

            for s_data in selections:
                existing_sel = await db.execute(
                    select(Selection).where(
                        Selection.market_id == market.id,
                        Selection.slug == s_data["slug"],
                    )
                )
                if not existing_sel.scalar_one_or_none():
                    db.add(Selection(market_id=market.id, **s_data))

        market_map[m_data["slug"]] = market

    await db.flush()
    print(f"  ✅ {len(markets)} markets seeded with selections")


async def seed_bookmakers(db: AsyncSession):
    """Create bookmakers."""
    bookies = [
        {"name": "Bet365", "slug": "bet365"},
        {"name": "Betano", "slug": "betano"},
        {"name": "Pixbet", "slug": "pixbet"},
        {"name": "Sportingbet", "slug": "sportingbet"},
        {"name": "Betfair", "slug": "betfair"},
        {"name": "1xBet", "slug": "1xbet"},
        {"name": "Novibet", "slug": "novibet"},
    ]

    for b_data in bookies:
        existing = await db.execute(select(Bookmaker).where(Bookmaker.slug == b_data["slug"]))
        if not existing.scalar_one_or_none():
            db.add(Bookmaker(**b_data))

    await db.flush()
    print(f"  ✅ {len(bookies)} bookmakers seeded")


async def seed_admin_user(db: AsyncSession):
    """Create default admin user."""
    existing = await db.execute(select(User).where(User.email == "admin@betvision.ai"))
    if not existing.scalar_one_or_none():
        # Get admin role
        role_result = await db.execute(select(Role).where(Role.name == "admin"))
        admin_role = role_result.scalar_one_or_none()

        if admin_role:
            admin = User(
                email="admin@betvision.ai",
                username="admin",
                hashed_password=get_password_hash("Admin@123"),
                full_name="Administrador BetVision",
                role_id=admin_role.id,
                is_verified=True,
            )
            db.add(admin)

    await db.flush()
    print("  ✅ Admin user seeded (admin@betvision.ai / Admin@123)")


async def seed_sample_matches(db: AsyncSession, team_map: dict, comp_map: dict):
    """Create sample matches for development."""
    # Check if matches already exist
    existing = await db.execute(select(Match).limit(1))
    if existing.scalar_one_or_none():
        print("  ⏭️  Matches already exist, skipping")
        return

    # Get Brasileirão season
    br_comp = comp_map.get("brasileirao-serie-a")
    if not br_comp:
        print("  ⚠️  Brasileirão not found, skipping matches")
        return

    season_result = await db.execute(
        select(Season).where(
            Season.competition_id == br_comp.id,
            Season.is_current == True,
        )
    )
    season = season_result.scalar_one_or_none()
    if not season:
        print("  ⚠️  Season not found, skipping matches")
        return

    br_teams = [
        team_map.get(s) for s in [
            "flamengo", "palmeiras", "sao-paulo", "corinthians",
            "santos", "gremio", "internacional", "atletico-mg",
            "fluminense", "botafogo", "cruzeiro", "vasco",
            "fortaleza", "bahia", "athletico-pr", "bragantino",
        ]
    ]
    br_teams = [t for t in br_teams if t is not None]

    # Generate matches for next 7 days
    today = datetime.now(timezone.utc)
    matches = []
    for i in range(20):
        # Pick 2 random teams
        import random
        home, away = random.sample(br_teams, 2)

        # Random match day
        days_ahead = random.randint(0, 7)
        hours = random.randint(13, 21)
        kickoff = today.replace(hour=hours, minute=0, second=0, microsecond=0) + timedelta(days=days_ahead)

        match = Match(
            season_id=season.id,
            home_team_id=home.id,
            away_team_id=away.id,
            kickoff_time=kickoff,
            status="scheduled",
            round=random.randint(1, 38),
        )
        matches.append(match)

    db.add_all(matches)
    await db.flush()
    print(f"  ✅ {len(matches)} sample matches seeded")


async def main():
    """Run all seeds."""
    print("\n🌱 Running database seeds...\n")

    # Create engine
    engine = create_async_engine(settings.DATABASE_URL, echo=False)
    async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session() as db:
        # Check if tables exist, create if not
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("  ✅ Tables ensured\n")

        await seed_roles(db)
        await seed_permissions(db)
        await seed_plans(db)
        country_map = await seed_countries(db)
        comp_map = await seed_competitions(db, country_map)
        team_map = await seed_teams(db, country_map)
        await seed_markets(db)
        await seed_bookmakers(db)
        await seed_admin_user(db)
        await seed_sample_matches(db, team_map, comp_map)

        await db.commit()

    await engine.dispose()
    print("\n✅ All seeds completed successfully!\n")


if __name__ == "__main__":
    asyncio.run(main())
