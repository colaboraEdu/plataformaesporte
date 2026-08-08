"""BetVision AI — Python SDK Client

Usage:
    from betvision import BetVisionClient

    client = BetVisionClient(api_key="bv_your_key_here")
    opportunities = client.opportunities.list(limit=10)
    matches = client.matches.today()
"""

from typing import Optional
import requests


class BetVisionClient:
    """Main client for BetVision AI API."""

    def __init__(self, api_key: str, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "BetVision-SDK/1.0",
        })

        self.opportunities = OpportunitiesAPI(self)
        self.matches = MatchesAPI(self)
        self.teams = TeamsAPI(self)
        self.competitions = CompetitionsAPI(self)
        self.strategies = StrategiesAPI(self)
        self.hermes = HermesAPI(self)

    def _get(self, path: str, params: Optional[dict] = None) -> dict:
        r = self.session.get(f"{self.base_url}/api/v1{path}", params=params)
        r.raise_for_status()
        return r.json()

    def _post(self, path: str, params: Optional[dict] = None) -> dict:
        r = self.session.post(f"{self.base_url}/api/v1{path}", params=params)
        r.raise_for_status()
        return r.json()


class OpportunitiesAPI:
    def __init__(self, client: BetVisionClient): self._c = client
    def list(self, limit: int = 50, min_ev: float = 0, **kwargs) -> dict:
        return self._c._get("/opportunities", {"limit": limit, "min_ev": min_ev, **kwargs})
    def for_match(self, match_id: str) -> dict:
        return self._c._get(f"/opportunities/match/{match_id}")
    def dashboard(self) -> dict:
        return self._c._get("/opportunities/dashboard")


class MatchesAPI:
    def __init__(self, client: BetVisionClient): self._c = client
    def list(self, **kwargs) -> dict:
        return self._c._get("/catalog/matches", kwargs)
    def today(self) -> dict:
        return self._c._get("/catalog/matches/today")
    def live(self) -> dict:
        return self._c._get("/catalog/matches/live")
    def get(self, match_id: str) -> dict:
        return self._c._get(f"/catalog/matches/{match_id}")


class TeamsAPI:
    def __init__(self, client: BetVisionClient): self._c = client
    def list(self, **kwargs) -> dict:
        return self._c._get("/catalog/teams", kwargs)
    def search(self, query: str) -> dict:
        return self._c._get("/catalog/search", {"q": query})


class CompetitionsAPI:
    def __init__(self, client: BetVisionClient): self._c = client
    def list(self) -> dict:
        return self._c._get("/catalog/competitions")


class StrategiesAPI:
    def __init__(self, client: BetVisionClient): self._c = client
    def list(self) -> dict:
        return self._c._get("/strategies")
    def create(self, name: str, **kwargs) -> dict:
        return self._c._post("/strategies", {"name": name, **kwargs})
    def backtest(self, strategy_id: str, **kwargs) -> dict:
        return self._c._post(f"/strategies/{strategy_id}/backtest", kwargs)


class HermesAPI:
    def __init__(self, client: BetVisionClient): self._c = client
    def chat(self, question: str) -> dict:
        return self._c._post("/hermes/chat", {"question": question})


# Convenience function
def connect(api_key: str, base_url: str = "http://localhost:8000") -> BetVisionClient:
    return BetVisionClient(api_key=api_key, base_url=base_url)
