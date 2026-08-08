"""Poisson model for goal prediction in football matches.

Based on Dixon-Coles (1997) methodology with extensions for
over/under, both teams to score, and correct score probabilities.
"""

import math
from dataclasses import dataclass
from typing import Optional

import numpy as np
from scipy.stats import poisson


@dataclass
class PoissonMatchInput:
    """Input features for Poisson goal prediction."""

    # Team strengths (expected goals for/against per match)
    home_attack: float  # Home team attacking strength
    home_defense: float  # Home team defensive weakness
    away_attack: float  # Away team attacking strength
    away_defense: float  # Away team defensive weakness

    # League averages
    league_avg_home_goals: float
    league_avg_away_goals: float

    # Context multipliers (optional)
    home_advantage: float = 1.15  # Typical home advantage factor
    form_multiplier_home: float = 1.0
    form_multiplier_away: float = 1.0
    motivation_factor: float = 1.0
    injury_impact_home: float = 0.0  # -0.1 to 0 (reduces strength)
    injury_impact_away: float = 0.0


@dataclass
class PoissonPrediction:
    """Output of Poisson goal prediction."""

    # Expected goals
    lambda_home: float
    lambda_away: float

    # Match result probabilities
    prob_home_win: float
    prob_draw: float
    prob_away_win: float

    # Goal totals
    prob_over_05: float
    prob_over_15: float
    prob_over_25: float
    prob_over_35: float
    prob_over_45: float

    prob_under_05: float
    prob_under_15: float
    prob_under_25: float
    prob_under_35: float
    prob_under_45: float

    # Both teams to score
    prob_btts_yes: float
    prob_btts_no: float

    # Score probabilities (top results)
    score_matrix: list[dict]  # [{"home": x, "away": y, "prob": p}, ...]

    # Model metadata
    max_goals: int = 10
    rho: float = 0.0  # Dixon-Coles low-score correlation


def dixon_coles_correction(home_goals: int, away_goals: int, lambda_h: float, lambda_a: float, rho: float) -> float:
    """Apply Dixon-Coles low-score correlation correction.

    Reference: Dixon & Coles (1997) "Modelling Association Football Scores"
    """
    if home_goals == 0 and away_goals == 0:
        correction = 1 - lambda_h * lambda_a * rho
    elif home_goals == 0 and away_goals == 1:
        correction = 1 + lambda_h * rho
    elif home_goals == 1 and away_goals == 0:
        correction = 1 + lambda_a * rho
    elif home_goals == 1 and away_goals == 1:
        correction = 1 - rho
    else:
        correction = 1.0

    return max(correction, 0.0)


def predict_goals(input_data: PoissonMatchInput, max_goals: int = 10, rho: float = -0.05) -> PoissonPrediction:
    """Generate Poisson goal prediction for a match.

    Args:
        input_data: Match features and team strengths
        max_goals: Maximum goals to consider in score matrix
        rho: Dixon-Coles correlation parameter (typically -0.05 to -0.13)

    Returns:
        PoissonPrediction with all probability outputs
    """
    # Calculate expected goals (lambda) for each team
    home_factor = input_data.home_attack * input_data.away_defense
    away_factor = input_data.away_attack * input_data.home_defense

    # Normalized by league averages
    lambda_h = (
        home_factor
        * input_data.league_avg_home_goals
        * input_data.home_advantage
        * input_data.form_multiplier_home
        * input_data.motivation_factor
        * (1 + input_data.injury_impact_home)
    )
    lambda_a = (
        away_factor
        * input_data.league_avg_away_goals
        * input_data.form_multiplier_away
        * (1 + input_data.injury_impact_away)
    )

    # Ensure positive
    lambda_h = max(lambda_h, 0.1)
    lambda_a = max(lambda_a, 0.1)

    # Build score probability matrix
    score_matrix = []
    prob_home_win = 0.0
    prob_draw = 0.0
    prob_away_win = 0.0

    for i in range(max_goals + 1):
        for j in range(max_goals + 1):
            # Poisson probability
            p_i = poisson.pmf(i, lambda_h)
            p_j = poisson.pmf(j, lambda_a)

            # Dixon-Coles correction
            dc_correction = dixon_coles_correction(i, j, lambda_h, lambda_a, rho)
            joint_prob = p_i * p_j * dc_correction

            score_matrix.append({
                "home": i,
                "away": j,
                "prob": round(joint_prob, 6),
            })

            if i > j:
                prob_home_win += joint_prob
            elif i == j:
                prob_draw += joint_prob
            else:
                prob_away_win += joint_prob

    # Sort by probability descending
    score_matrix.sort(key=lambda x: x["prob"], reverse=True)

    # Calculate over/under probabilities
    prob_over_05 = prob_under_05 = 0.0
    prob_over_15 = prob_under_15 = 0.0
    prob_over_25 = prob_under_25 = 0.0
    prob_over_35 = prob_under_35 = 0.0
    prob_over_45 = prob_under_45 = 0.0

    for entry in score_matrix:
        total_goals = entry["home"] + entry["away"]
        p = entry["prob"]

        if total_goals > 0: prob_over_05 += p
        if total_goals > 1: prob_over_15 += p
        if total_goals > 2: prob_over_25 += p
        if total_goals > 3: prob_over_35 += p
        if total_goals > 4: prob_over_45 += p

        if total_goals < 1: prob_under_05 += p
        if total_goals < 2: prob_under_15 += p
        if total_goals < 3: prob_under_25 += p
        if total_goals < 4: prob_under_35 += p
        if total_goals < 5: prob_under_45 += p

    # Both teams to score
    prob_btts_yes = 0.0
    for entry in score_matrix:
        if entry["home"] > 0 and entry["away"] > 0:
            prob_btts_yes += entry["prob"]
    prob_btts_no = 1.0 - prob_btts_yes

    return PoissonPrediction(
        lambda_home=lambda_h,
        lambda_away=lambda_a,
        prob_home_win=round(prob_home_win, 4),
        prob_draw=round(prob_draw, 4),
        prob_away_win=round(prob_away_win, 4),
        prob_over_05=round(prob_over_05, 4),
        prob_over_15=round(prob_over_15, 4),
        prob_over_25=round(prob_over_25, 4),
        prob_over_35=round(prob_over_35, 4),
        prob_over_45=round(prob_over_45, 4),
        prob_under_05=round(prob_under_05, 4),
        prob_under_15=round(prob_under_15, 4),
        prob_under_25=round(prob_under_25, 4),
        prob_under_35=round(prob_under_35, 4),
        prob_under_45=round(prob_under_45, 4),
        prob_btts_yes=round(prob_btts_yes, 4),
        prob_btts_no=round(prob_btts_no, 4),
        score_matrix=score_matrix[:20],  # Top 20 scores
        max_goals=max_goals,
        rho=rho,
    )
