"""Pydantic schemas for sports catalog entities."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class CountryResponse(BaseModel):
    id: uuid.UUID
    name: str
    code: str
    code_2: Optional[str] = None
    continent: Optional[str] = None
    flag_url: Optional[str] = None
    is_active: bool

    model_config = {"from_attributes": True}


class CompetitionResponse(BaseModel):
    id: uuid.UUID
    name: str
    short_name: Optional[str] = None
    slug: str
    type: str
    category: Optional[str] = None
    division: int
    has_full_stats: bool
    has_odds: bool
    has_lineups: bool
    priority: int
    is_active: bool
    logo_url: Optional[str] = None
    country: Optional[CountryResponse] = None

    model_config = {"from_attributes": True}


class SeasonResponse(BaseModel):
    id: uuid.UUID
    name: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    is_current: bool

    model_config = {"from_attributes": True}


class TeamResponse(BaseModel):
    id: uuid.UUID
    name: str
    short_name: Optional[str] = None
    slug: str
    logo_url: Optional[str] = None
    is_active: bool
    country: Optional[CountryResponse] = None

    model_config = {"from_attributes": True}


class PlayerResponse(BaseModel):
    id: uuid.UUID
    name: str
    short_name: Optional[str] = None
    position: Optional[str] = None
    jersey_number: Optional[int] = None
    photo_url: Optional[str] = None
    is_active: bool
    team: Optional[TeamResponse] = None

    model_config = {"from_attributes": True}


class StadiumResponse(BaseModel):
    id: uuid.UUID
    name: str
    city: Optional[str] = None
    capacity: Optional[int] = None
    surface: Optional[str] = None
    image_url: Optional[str] = None

    model_config = {"from_attributes": True}


class RefereeResponse(BaseModel):
    id: uuid.UUID
    name: str
    avg_yellow_cards: Optional[float] = None
    avg_red_cards: Optional[float] = None
    avg_fouls: Optional[float] = None
    avg_penalties: Optional[float] = None
    is_active: bool

    model_config = {"from_attributes": True}


class MatchResponse(BaseModel):
    id: uuid.UUID
    home_team: TeamResponse
    away_team: TeamResponse
    competition: Optional[CompetitionResponse] = None
    kickoff_time: datetime
    status: str
    home_score: Optional[int] = None
    away_score: Optional[int] = None
    round: Optional[int] = None
    round_name: Optional[str] = None
    stadium: Optional[StadiumResponse] = None
    referee: Optional[RefereeResponse] = None
    weather_summary: Optional[str] = None
    has_lineups: bool
    has_stats: bool
    data_quality_score: Optional[float] = None

    model_config = {"from_attributes": True}


class MatchListResponse(BaseModel):
    items: list[MatchResponse]
    total: int
    page: int
    page_size: int
    pages: int


class CompetitionListResponse(BaseModel):
    items: list[CompetitionResponse]
    total: int
    page: int
    page_size: int
    pages: int
