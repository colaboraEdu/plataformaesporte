"""Sports catalog models: countries, competitions, teams, matches, etc."""

import uuid
from datetime import date, datetime
from typing import Optional

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.base import UUIDPrimaryKeyMixin, TimestampMixin


class Country(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Country entity."""

    __tablename__ = "country"

    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(3), unique=True, nullable=False)  # ISO 3166-1 alpha-3
    code_2: Mapped[Optional[str]] = mapped_column(String(2), unique=True, nullable=True)  # ISO 3166-1 alpha-2
    continent: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    flag_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    competitions: Mapped[list["Competition"]] = relationship("Competition", back_populates="country")
    teams: Mapped[list["Team"]] = relationship("Team", back_populates="country")
    players: Mapped[list["Player"]] = relationship("Player", back_populates="nationality")


class Competition(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """League, cup, or tournament."""

    __tablename__ = "competition"

    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    short_name: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    slug: Mapped[str] = mapped_column(String(100), nullable=False)
    type: Mapped[str] = mapped_column(String(30), default="league")  # league, cup, super_cup, continental
    category: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # professional, women, youth

    country_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("country.id"), nullable=False
    )
    country: Mapped[Country] = relationship("Country", back_populates="competitions")

    # Hierarchy
    division: Mapped[int] = mapped_column(Integer, default=1)  # 1 = first division

    # Coverage
    has_full_stats: Mapped[bool] = mapped_column(Boolean, default=False)
    has_odds: Mapped[bool] = mapped_column(Boolean, default=False)
    has_lineups: Mapped[bool] = mapped_column(Boolean, default=False)
    priority: Mapped[int] = mapped_column(Integer, default=0)  # Higher = more important
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Logo
    logo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    seasons: Mapped[list["Season"]] = relationship("Season", back_populates="competition")


class Season(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A season of a competition."""

    __tablename__ = "season"

    competition_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("competition.id"), nullable=False
    )
    competition: Mapped[Competition] = relationship("Competition", back_populates="seasons")

    name: Mapped[str] = mapped_column(String(50), nullable=False)  # e.g., "2025"
    start_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    end_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    is_current: Mapped[bool] = mapped_column(Boolean, default=False)

    matches: Mapped[list["Match"]] = relationship("Match", back_populates="season")


class Team(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Football team/club."""

    __tablename__ = "team"

    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    short_name: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    slug: Mapped[str] = mapped_column(String(100), nullable=False)

    country_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("country.id"), nullable=False
    )
    country: Mapped[Country] = relationship("Country", back_populates="teams")

    # Media
    logo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    stadium_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("stadium.id"), nullable=True
    )

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    stadium: Mapped[Optional["Stadium"]] = relationship("Stadium", back_populates="teams")
    players: Mapped[list["Player"]] = relationship("Player", back_populates="team")
    home_matches: Mapped[list["Match"]] = relationship(
        "Match", foreign_keys="Match.home_team_id", back_populates="home_team"
    )
    away_matches: Mapped[list["Match"]] = relationship(
        "Match", foreign_keys="Match.away_team_id", back_populates="away_team"
    )


class Player(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Football player."""

    __tablename__ = "player"

    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    short_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    team_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("team.id"), nullable=True
    )
    team: Mapped[Optional[Team]] = relationship("Team", back_populates="players")

    nationality_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("country.id"), nullable=True
    )
    nationality: Mapped[Optional[Country]] = relationship("Country", back_populates="players")

    # Attributes
    position: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)  # GK, DEF, MID, FWD
    jersey_number: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    birth_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    height_cm: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    weight_kg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Media
    photo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)


class Coach(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Team coach/manager."""

    __tablename__ = "coach"

    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    team_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("team.id"), nullable=True
    )
    nationality_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("country.id"), nullable=True
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    photo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)


class Referee(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Match referee."""

    __tablename__ = "referee"

    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    nationality_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("country.id"), nullable=True
    )

    # Statistics (lifetime averages)
    avg_yellow_cards: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    avg_red_cards: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    avg_fouls: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    avg_penalties: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    avg_extra_time: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # minutes

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Stadium(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Football stadium/venue."""

    __tablename__ = "stadium"

    name: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    country_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("country.id"), nullable=True
    )
    capacity: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    surface: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # natural, artificial
    image_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    teams: Mapped[list[Team]] = relationship("Team", back_populates="stadium")
    matches: Mapped[list["Match"]] = relationship("Match", back_populates="stadium")


class Match(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """A football match/fixture."""

    __tablename__ = "match"

    # External IDs
    provider_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    provider_name: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Teams
    home_team_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("team.id"), nullable=False
    )
    away_team_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("team.id"), nullable=False
    )
    home_team: Mapped[Team] = relationship("Team", foreign_keys=[home_team_id], back_populates="home_matches")
    away_team: Mapped[Team] = relationship("Team", foreign_keys=[away_team_id], back_populates="away_matches")

    # Competition
    season_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("season.id"), nullable=False
    )
    season: Mapped[Season] = relationship("Season", back_populates="matches")
    round: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    round_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Venue
    stadium_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("stadium.id"), nullable=True
    )
    stadium: Mapped[Optional[Stadium]] = relationship("Stadium", back_populates="matches")

    # Date/Time
    kickoff_time: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )

    # Status
    status: Mapped[str] = mapped_column(
        String(30), default="scheduled", nullable=False
        # scheduled, live, finished, postponed, canceled, abandoned
    )
    elapsed_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    has_lineups: Mapped[bool] = mapped_column(Boolean, default=False)
    has_stats: Mapped[bool] = mapped_column(Boolean, default=False)

    # Result
    home_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    away_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    home_ht_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    away_ht_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Referee
    referee_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("referee.id"), nullable=True
    )

    # Weather
    weather_summary: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    temperature_c: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    humidity_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    wind_speed: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Match importance
    importance_level: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # 0-1
    match_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # regular, derby, final, etc.

    # Data quality
    data_quality_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # 0-100
    last_data_update: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class Lineup(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Starting lineup for a match."""

    __tablename__ = "lineup"

    match_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("match.id"), nullable=False
    )
    team_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("team.id"), nullable=False
    )
    player_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("player.id"), nullable=False
    )
    position: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
    is_starter: Mapped[bool] = mapped_column(Boolean, default=True)
    formation: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)


class Injury(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Player injury/suspension record."""

    __tablename__ = "injury"

    player_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("player.id"), nullable=False
    )
    team_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("team.id"), nullable=False
    )
    type: Mapped[str] = mapped_column(String(30), nullable=False)  # injury, suspension, illness, doubt
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    start_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    expected_return: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    is_confirmed: Mapped[bool] = mapped_column(Boolean, default=False)


class MatchStatistic(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Per-match statistics for a team."""

    __tablename__ = "match_statistic"

    match_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("match.id"), nullable=False
    )
    team_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("team.id"), nullable=False
    )

    # Result
    goals: Mapped[int] = mapped_column(Integer, default=0)
    xg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Shots
    shots: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    shots_on_target: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    big_chances: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    big_chances_missed: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Possession & Passing
    possession_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    passes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    accurate_passes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    progressive_passes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    crosses: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Defense
    tackles: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    interceptions: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    clearances: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    fouls: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Cards
    yellow_cards: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    red_cards: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Corners
    corners: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Advanced
    xga: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # Expected goals against
    ppda: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # Passes per defensive action
    attacks_dangerous: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    entries_final_third: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)


class TeamStatistic(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    """Aggregated team statistics over a period."""

    __tablename__ = "team_statistic"

    team_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("team.id"), nullable=False
    )
    season_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("season.id"), nullable=True
    )

    # Period descriptor
    period_type: Mapped[str] = mapped_column(String(30), nullable=False)  # overall, home, away, last_5, last_10
    matches_count: Mapped[int] = mapped_column(Integer, default=0)

    # Aggregated stats (averages and totals)
    goals_for: Mapped[float] = mapped_column(Float, default=0)
    goals_against: Mapped[float] = mapped_column(Float, default=0)
    xg_for: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    xg_against: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    shots_for: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    shots_against: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    possession_avg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # Form
    wins: Mapped[int] = mapped_column(Integer, default=0)
    draws: Mapped[int] = mapped_column(Integer, default=0)
    losses: Mapped[int] = mapped_column(Integer, default=0)
    clean_sheets: Mapped[int] = mapped_column(Integer, default=0)
    failed_to_score: Mapped[int] = mapped_column(Integer, default=0)
    both_scored: Mapped[int] = mapped_column(Integer, default=0)
    over_25: Mapped[int] = mapped_column(Integer, default=0)

    # Cards avg
    yellow_cards_avg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    red_cards_avg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    corners_avg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
