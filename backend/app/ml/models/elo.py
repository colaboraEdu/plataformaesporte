"""Elo Rating system for football team strength estimation.

Based on the Elo rating system adapted for football, similar to
Club Elo and FIFA rankings methodology.
"""

import math
from dataclasses import dataclass
from typing import Optional


# Default starting ratings
DEFAULT_ELO = 1500.0
HOME_ADVANTAGE_ELO = 100.0  # Home field advantage in Elo points


@dataclass
class EloResult:
    """Result of an Elo rating update or prediction."""

    team_a_elo: float
    team_b_elo: float
    elo_diff: float
    prob_team_a_win: float
    prob_draw: float
    prob_team_b_win: float


def expected_score(rating_a: float, rating_b: float) -> float:
    """Calculate expected score for team A against team B.

    Returns probability between 0 and 1.
    """
    return 1.0 / (1.0 + math.pow(10, (rating_b - rating_a) / 400.0))


def predict_match_elo(
    home_elo: float,
    away_elo: float,
    home_advantage: float = HOME_ADVANTAGE_ELO,
) -> EloResult:
    """Predict match outcome probabilities using Elo ratings.

    Args:
        home_elo: Home team's Elo rating
        away_elo: Away team's Elo rating
        home_advantage: Home advantage in Elo points (typically 100)

    Returns:
        EloResult with win/draw/loss probabilities
    """
    # Adjust home team rating for home advantage
    adjusted_home_elo = home_elo + home_advantage
    elo_diff = adjusted_home_elo - away_elo

    # Expected home win probability
    exp_home = expected_score(adjusted_home_elo, away_elo)

    # Draw probability model (based on empirical football data)
    # Draw probability peaks when teams are evenly matched
    draw_factor = math.exp(-(elo_diff ** 2) / (2 * 400 ** 2))
    prob_draw = 0.25 * draw_factor  # Max draw prob ~25% for evenly matched teams

    # Adjust win probabilities
    prob_home_win = exp_home - prob_draw / 2
    prob_away_win = (1 - exp_home) - prob_draw / 2

    # Ensure non-negative
    prob_home_win = max(prob_home_win, 0.0)
    prob_away_win = max(prob_away_win, 0.0)

    # Normalize
    total = prob_home_win + prob_draw + prob_away_win
    if total > 0:
        prob_home_win /= total
        prob_draw /= total
        prob_away_win /= total

    return EloResult(
        team_a_elo=home_elo,
        team_b_elo=away_elo,
        elo_diff=elo_diff,
        prob_team_a_win=round(prob_home_win, 4),
        prob_draw=round(prob_draw, 4),
        prob_team_b_win=round(prob_away_win, 4),
    )


def update_elo(
    rating_a: float,
    rating_b: float,
    score_a: float,  # 1 = win, 0.5 = draw, 0 = loss
    k_factor: float = 32.0,
    goal_diff: int = 0,
    home_advantage: float = HOME_ADVANTAGE_ELO,
) -> tuple[float, float]:
    """Update Elo ratings after a match.

    Args:
        rating_a: Team A's pre-match Elo
        rating_b: Team B's pre-match Elo
        score_a: Actual result for Team A (1=win, 0.5=draw, 0=loss)
        k_factor: K-factor controlling rating change magnitude
        goal_diff: Goal difference (used to scale K-factor)
        home_advantage: Home field advantage

    Returns:
        Tuple of (new_rating_a, new_rating_b)
    """
    # Adjust for home advantage (assume team A is home)
    adjusted_a = rating_a + home_advantage
    expected_a = expected_score(adjusted_a, rating_b)
    expected_b = expected_score(rating_b, adjusted_a)

    # Goal difference multiplier
    if goal_diff > 0:
        goal_multiplier = min(math.sqrt(abs(goal_diff)), 3.0)
    else:
        goal_multiplier = 1.0

    # Update ratings
    delta_a = k_factor * goal_multiplier * (score_a - expected_a)
    delta_b = k_factor * goal_multiplier * ((1 - score_a) - expected_b)

    new_rating_a = rating_a + delta_a
    new_rating_b = rating_b + delta_b

    return round(new_rating_a, 1), round(new_rating_b, 1)


def calculate_team_strength_index(elo: float, league_avg: float = 1500.0) -> float:
    """Convert Elo rating to a normalized strength index (0-2 scale).

    Args:
        elo: Team's Elo rating
        league_avg: League average Elo

    Returns:
        Strength index where 1.0 = league average
    """
    diff = elo - league_avg
    return max(0.3, 1.0 + diff / 400.0)
