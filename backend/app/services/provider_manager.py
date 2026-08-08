"""Provider Manager — Orchestrates multiple data providers and compiles merged data.

Strategy: COMPILED (merge) — fetches from ALL sources in parallel and merges
the best data per field, with implicit failover and confidence scoring.
See docs/MERGE_ENGINE.md for full architecture.
"""

import asyncio
import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from app.core.resilience import CircuitBreaker, circuit_breakers, with_retry


# ── Provider Base ─────────────────────────────────────────────────────────

class BaseProvider:
    """Base class for all data providers."""

    name: str = "base"
    capabilities: list[str] = []  # matches, odds, stats, xg, lineups, logos, historical
    quality_score: float = 0.5  # 0-1 reliability
    base_url: str = ""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.breaker = circuit_breakers.get(self.name, CircuitBreaker(self.name))
        self.last_error: Optional[str] = None
        self.request_count = 0

    async def _get(self, path: str, params: Optional[dict] = None) -> dict:
        """HTTP GET with retry + circuit breaker."""
        import httpx

        self.request_count += 1

        async def do_request():
            async with httpx.AsyncClient(timeout=10) as client:
                headers = self._headers()
                response = await client.get(f"{self.base_url}{path}", params=params, headers=headers)
                response.raise_for_status()
                return response.json()

        try:
            return await self.breaker.call(do_request)
        except Exception as e:
            self.last_error = str(e)
            raise

    def _headers(self) -> dict:
        return {}

    def normalize_match(self, raw: dict) -> dict:
        """Convert provider format to common schema."""
        raise NotImplementedError

    def normalize_odds(self, raw: dict) -> dict:
        raise NotImplementedError


# ── Concrete Providers ────────────────────────────────────────────────────

class APIFootballProvider(BaseProvider):
    """API-Football (api-sports.io) — free tier 100 req/day.

    Used ONLY for exclusive data: injuries, lineups, referee.
    """

    name = "api_football"
    capabilities = ["matches", "lineups", "injuries", "referee", "stats"]
    quality_score = 0.90
    base_url = "https://v3.football.api-sports.io"

    def _headers(self) -> dict:
        return {"x-apisports-key": self.api_key or ""}

    async def get_lineups(self, fixture_id: str) -> list[dict]:
        data = await self._get(f"/fixtures/lineups", {"fixture": fixture_id})
        return data.get("response", [])

    async def get_injuries(self, fixture_id: str) -> list[dict]:
        data = await self._get(f"/fixtures/injuries", {"fixture": fixture_id})
        return data.get("response", [])

    async def get_fixtures(self, league: int, season: int) -> list[dict]:
        data = await self._get("/fixtures", {"league": league, "season": season})
        return data.get("response", [])


class FootballDataProvider(BaseProvider):
    """football-data.org — free tier 10 req/min, 12 competitions."""

    name = "football_data"
    capabilities = ["matches", "standings", "stats", "form"]
    quality_score = 0.85
    base_url = "https://api.football-data.org/v4"

    def _headers(self) -> dict:
        return {"X-Auth-Token": self.api_key or ""}

    async def get_matches(self, competition: str = "PL", status: str = "SCHEDULED") -> list[dict]:
        data = await self._get(f"/competitions/{competition}/matches", {"status": status})
        return data.get("matches", [])

    async def get_standings(self, competition: str = "PL") -> dict:
        data = await self._get(f"/competitions/{competition}/standings")
        return data

    def normalize_match(self, raw: dict) -> dict:
        home = raw.get("homeTeam", {})
        away = raw.get("awayTeam", {})
        return {
            "source": self.name,
            "source_id": str(raw.get("id", "")),
            "home_team": home.get("name", ""),
            "away_team": away.get("name", ""),
            "home_id": str(home.get("id", "")),
            "away_id": str(away.get("id", "")),
            "kickoff": raw.get("utcDate", ""),
            "status": raw.get("status", "SCHEDULED"),
            "competition": raw.get("competition", {}).get("name", ""),
            "round": raw.get("matchday", None),
            "venue": raw.get("venue", ""),
        }


class TheSportsDBProvider(BaseProvider):
    """TheSportsDB — free via Patreon, ~100 req/100s. Logos/squads."""

    name = "thesportsdb"
    capabilities = ["logos", "squads", "teams"]
    quality_score = 0.70
    base_url = "https://www.thesportsdb.com/api/v1/json"

    async def get_team_logo(self, team_id: str) -> Optional[str]:
        data = await self._get(f"/{self.api_key or 1}/teams", {"id": team_id})
        teams = data.get("teams", [])
        if teams:
            return teams[0].get("strTeamBadge") or teams[0].get("strTeamLogo")
        return None

    async def get_team_squad(self, team_id: str) -> list[dict]:
        data = await self._get(f"/{self.api_key or 1}/lookupsquad", {"id": team_id})
        return data.get("player", [])


class TheOddsAPIProvider(BaseProvider):
    """The Odds API — free tier 500 req/month. Real-time odds."""

    name = "the_odds_api"
    capabilities = ["odds"]
    quality_score = 0.92
    base_url = "https://api.the-odds-api.com/v4"

    async def get_odds(self, sport: str = "soccer_brazil_campeonato") -> list[dict]:
        data = await self._get(
            "/sports/soccer_brazil_campeonato/odds",
            {"apiKey": self.api_key, "regions": "br", "markets": "h2h,totals", "oddsFormat": "decimal"},
        )
        return data

    async def get_sports(self) -> list[dict]:
        data = await self._get("/sports", {"apiKey": self.api_key})
        return data


class OpenLigaDBProvider(BaseProvider):
    """OpenLigaDB — completely free, no auth, German leagues fallback."""

    name = "openligadb"
    capabilities = ["matches", "standings"]
    quality_score = 0.75
    base_url = "https://api.openligadb.de"

    async def get_matchdata(self, league: int = 4747, season: int = 2025) -> list[dict]:
        data = await self._get(f"/getmatchdata/{league}/{season}")
        return data


class StatsBombProvider(BaseProvider):
    """StatsBomb Open Data — free, unlimited, historical event data with xG."""

    name = "statsbomb"
    capabilities = ["xg", "events", "historical"]
    quality_score = 0.95
    base_url = "https://raw.githubusercontent.com/statsbomb/open-data/master/data"

    async def get_matches(self, competition_id: int = 37, season_id: int = 42) -> list[dict]:
        # GitHub raw JSON — no auth
        data = await self._get(
            f"/matches/{competition_id}/{season_id}.json"
        )
        return data

    async def get_events(self, match_id: int) -> list[dict]:
        data = await self._get(f"/events/{match_id}.json")
        return data


class FootballDataCoUKProvider(BaseProvider):
    """football-data.co.uk — free CSV downloads, 30 years historical odds."""

    name = "football_data_co_uk"
    capabilities = ["historical", "historical_odds"]
    quality_score = 0.90
    base_url = "https://www.football-data.co.uk/mmz4281"

    async def get_historical(self, season: str = "2526", league: str = "E0") -> bytes:
        import httpx
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(f"{self.base_url}/{season}/{league}.csv")
            response.raise_for_status()
            return response.content


# ── Compiled Data Models ──────────────────────────────────────────────────

@dataclass
class CompiledMatch:
    """Merged match data from multiple providers."""

    canonical_id: str
    home_team: str
    away_team: str
    kickoff: Optional[str] = None
    status: str = "scheduled"
    competition: str = ""
    round: Optional[int] = None
    venue: Optional[str] = None
    referee: Optional[str] = None
    home_logo: Optional[str] = None
    away_logo: Optional[str] = None
    confidence_score: float = 0.0
    sources: list[str] = field(default_factory=list)
    source_ids: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "id": self.canonical_id,
            "home_team": self.home_team,
            "away_team": self.away_team,
            "kickoff": self.kickoff,
            "status": self.status,
            "competition": self.competition,
            "round": self.round,
            "venue": self.venue,
            "referee": self.referee,
            "home_logo": self.home_logo,
            "away_logo": self.away_logo,
            "confidence_score": self.confidence_score,
            "sources": self.sources,
            "source_ids": self.source_ids,
        }


@dataclass
class CompiledOdds:
    """Merged odds from multiple providers — best odd per selection."""

    match_ref: str
    market: str
    selections: dict = field(default_factory=dict)  # {selection: {odd, bookmaker, source}}
    best_odds: dict = field(default_factory=dict)  # {selection: best_odd}
    bookmakers_covered: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "match_ref": self.match_ref,
            "market": self.market,
            "best_odds": self.best_odds,
            "bookmakers": self.bookmakers_covered,
            "selections_detail": self.selections,
        }


# ── Provider Manager (Orchestrator) ──────────────────────────────────────

class ProviderManager:
    """Fetches from ALL providers in parallel and compiles merged data."""

    # Field priority: which source wins per data field
    FIELD_PRIORITY = {
        "odds": ["the_odds_api", "bzzoiro", "api_football"],
        "xg": ["statsbomb", "api_football"],
        "lineups": ["api_football", "football_data"],
        "injuries": ["api_football"],
        "form": ["football_data", "api_football"],
        "standings": ["football_data", "api_football", "openligadb"],
        "logos": ["thesportsdb", "api_football"],
        "squads": ["thesportsdb", "api_football"],
        "referee": ["api_football", "football_data"],
    }

    def __init__(self, config: dict):
        """config: {provider_name: {"api_key": ..., "enabled": bool}}"""
        self.providers: dict[str, BaseProvider] = {}
        self._register_providers(config)

    def _register_providers(self, config: dict):
        registry = {
            "api_football": APIFootballProvider,
            "football_data": FootballDataProvider,
            "thesportsdb": TheSportsDBProvider,
            "the_odds_api": TheOddsAPIProvider,
            "openligadb": OpenLigaDBProvider,
            "statsbomb": StatsBombProvider,
            "football_data_co_uk": FootballDataCoUKProvider,
        }
        for name, cls in registry.items():
            conf = config.get(name, {})
            if conf.get("enabled", True):
                self.providers[name] = cls(api_key=conf.get("api_key"))

    def get_provider(self, name: str) -> Optional[BaseProvider]:
        return self.providers.get(name)

    def providers_with_capability(self, capability: str) -> list[BaseProvider]:
        return [p for p in self.providers.values() if capability in p.capabilities]

    # ── Compiled Match ────────────────────────────────────────────────────

    async def fetch_match_compiled(self, match_ref: dict) -> CompiledMatch:
        """Fetch match from ALL sources in parallel and merge."""
        tasks = []
        for provider in self.providers_with_capability("matches"):
            tasks.append(self._safe_fetch(provider, match_ref))

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Filter successful results
        valid = [r for r in results if isinstance(r, dict) and r.get("home_team")]

        if not valid:
            raise RuntimeError(f"No provider returned data for match {match_ref}")

        return self._merge_matches(valid)

    async def _safe_fetch(self, provider: BaseProvider, ref: dict):
        """Fetch with error handling per provider."""
        try:
            return await with_retry(
                lambda: provider.get_matches(**ref) if provider.name != "api_football"
                else provider.get_fixtures(ref.get("league", 2013), ref.get("season", 2025)),
                max_retries=2,
            )
        except Exception as e:
            provider.last_error = str(e)
            return None

    def _merge_matches(self, raw_matches: list[dict]) -> CompiledMatch:
        """Merge raw matches from multiple sources into one compiled match."""
        # Use first source as base, then fill from others
        base = raw_matches[0]
        merged = {
            "home_team": base.get("home_team", ""),
            "away_team": base.get("away_team", ""),
            "kickoff": base.get("kickoff"),
            "status": base.get("status", "scheduled"),
            "competition": base.get("competition", ""),
            "round": base.get("round"),
            "venue": base.get("venue"),
            "source_ids": {},
            "sources": [],
        }

        for raw in raw_matches:
            source = raw.get("source", "unknown")
            merged["sources"].append(source)
            merged["source_ids"][source] = raw.get("source_id")

            # Fill missing fields from other sources
            for field_name in ["kickoff", "status", "competition", "round", "venue"]:
                if not merged.get(field_name) and raw.get(field_name):
                    merged[field_name] = raw[field_name]

        # Canonical ID: hash of home/away/kickoff for dedup
        canonical = hashlib.md5(
            f"{merged['home_team']}|{merged['away_team']}|{merged.get('kickoff','')}".encode()
        ).hexdigest()[:12]

        # Confidence: agreement between sources
        confidence = min(0.99, 0.5 + 0.1 * len(merged["sources"]))

        return CompiledMatch(
            canonical_id=canonical,
            home_team=merged["home_team"],
            away_team=merged["away_team"],
            kickoff=merged["kickoff"],
            status=merged["status"],
            competition=merged["competition"],
            round=merged["round"],
            venue=merged["venue"],
            confidence_score=round(confidence, 2),
            sources=merged["sources"],
            source_ids=merged["source_ids"],
        )

    # ── Compiled Odds ─────────────────────────────────────────────────────

    async def fetch_odds_compiled(self, match_ref: dict) -> CompiledOdds:
        """Fetch odds from ALL odds providers and compile best odds."""
        tasks = []
        for provider in self.providers_with_capability("odds"):
            tasks.append(self._safe_fetch_odds(provider, match_ref))

        results = await asyncio.gather(*tasks, return_exceptions=True)
        valid = [r for r in results if isinstance(r, dict)]

        return self._merge_odds(valid, match_ref)

    async def _safe_fetch_odds(self, provider: BaseProvider, ref: dict):
        try:
            return await with_retry(lambda: provider.get_odds(**ref), max_retries=2)
        except Exception as e:
            provider.last_error = str(e)
            return None

    def _merge_odds(self, raw_odds_list: list[dict], match_ref: dict) -> CompiledOdds:
        """Merge odds from multiple providers — best odd per selection."""
        compiled = CompiledOdds(
            match_ref=match_ref.get("match_id", str(match_ref)),
            market="1x2",
        )

        for raw in raw_odds_list:
            bookmaker = raw.get("bookmaker", "unknown")
            compiled.bookmakers_covered.append(bookmaker)

            for market in raw.get("markets", []):
                for selection in market.get("outcomes", []):
                    name = selection.get("name", "")
                    price = selection.get("price", selection.get("odd", 0))
                    if not name or not price:
                        continue

                    if name not in compiled.selections or price > compiled.selections[name]["odd"]:
                        compiled.selections[name] = {
                            "odd": price,
                            "bookmaker": bookmaker,
                            "source": raw.get("source", "unknown"),
                        }

        # Extract best odds
        compiled.best_odds = {
            name: data["odd"] for name, data in compiled.selections.items()
        }
        compiled.bookmakers_covered = list(set(compiled.bookmakers_covered))

        return compiled

    # ── Stats & Health ────────────────────────────────────────────────────

    def get_provider_health(self) -> list[dict]:
        """Get health status of all providers."""
        health = []
        for name, provider in self.providers.items():
            health.append({
                "name": name,
                "capabilities": provider.capabilities,
                "quality_score": provider.quality_score,
                "breaker_state": provider.breaker.get_stats().get("state", "closed"),
                "last_error": provider.last_error,
                "request_count": provider.request_count,
            })
        return health
