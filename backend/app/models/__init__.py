"""SQLAlchemy models — all models must be imported here for Alembic autogenerate."""

from app.core.database import Base

from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin
from app.models.user import Permission, Role, User
from app.models.subscription import Plan, Subscription
from app.models.sports import (
    Coach,
    Country,
    Competition,
    Injury,
    Lineup,
    Match,
    MatchStatistic,
    Player,
    Referee,
    Season,
    Stadium,
    Team,
    TeamStatistic,
)
from app.models.odds import Bookmaker, Market, OddsSnapshot, Selection
from app.models.prediction import Feature, ModelVersion, Prediction, PredictionModel
from app.models.analysis import Backtest, BacktestResult, Opportunity, Strategy, StrategyRule
from app.models.bankroll import Bankroll, BankrollTransaction, BetRecord
from app.models.notification import Alert, AuditLog, Favorite, Notification
from app.models.provider import DataProvider, ProviderHealth

__all__ = [
    "Base",
    "TimestampMixin",
    "UUIDPrimaryKeyMixin",
    "Permission",
    "Role",
    "User",
    "Plan",
    "Subscription",
    "Coach",
    "Country",
    "Competition",
    "Injury",
    "Lineup",
    "Match",
    "MatchStatistic",
    "Player",
    "Referee",
    "Season",
    "Stadium",
    "Team",
    "TeamStatistic",
    "Bookmaker",
    "Market",
    "OddsSnapshot",
    "Selection",
    "Feature",
    "ModelVersion",
    "Prediction",
    "PredictionModel",
    "Backtest",
    "BacktestResult",
    "Opportunity",
    "Strategy",
    "StrategyRule",
    "Bankroll",
    "BankrollTransaction",
    "BetRecord",
    "Alert",
    "AuditLog",
    "Favorite",
    "Notification",
    "DataProvider",
    "ProviderHealth",
]
