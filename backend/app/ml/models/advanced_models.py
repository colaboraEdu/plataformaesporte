"""§12 — Advanced ML Models: Dixon-Coles, Markov Chains, Neural Networks, 
Time Series, Expected Goals (xG), Expected Points (xP)."""

import math
import random
from dataclasses import dataclass, field
from typing import Optional

import numpy as np


# ═══════════════════════════════════════════════════════════════════════════
# §12.1 — Dixon-Coles Model (1997)
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class DixonColesParams:
    """Dixon-Coles model parameters."""
    home_attack: float
    home_defense: float
    away_attack: float
    away_defense: float
    home_advantage: float = 1.15
    rho: float = -0.13  # Low-score correlation parameter
    max_goals: int = 15


class DixonColesModel:
    """Full Dixon-Coles implementation with low-score correlation.

    Reference: Dixon & Coles (1997) "Modelling Association Football Scores
    and Inefficiencies in the Football Betting Market"
    """

    def __init__(self, params: DixonColesParams):
        self.params = params

    def _lambda(self, attack: float, defense: float, home: bool) -> float:
        """Expected goals for a team."""
        base = attack * defense
        if home:
            base *= self.params.home_advantage
        return max(0.05, base)

    def _tau(self, home_goals: int, away_goals: int) -> float:
        """Dixon-Coles low-score correlation factor τ."""
        rho = self.params.rho
        lambda_h = self._lambda(self.params.home_attack, self.params.away_defense, True)
        lambda_a = self._lambda(self.params.away_attack, self.params.home_defense, False)

        if home_goals == 0 and away_goals == 0:
            return 1 - lambda_h * lambda_a * rho
        elif home_goals == 0 and away_goals == 1:
            return 1 + lambda_h * rho
        elif home_goals == 1 and away_goals == 0:
            return 1 + lambda_a * rho
        elif home_goals == 1 and away_goals == 1:
            return 1 - rho
        else:
            return 1.0

    def predict(self) -> dict:
        """Full Dixon-Coles prediction with score matrix."""
        lambda_h = self._lambda(self.params.home_attack, self.params.away_defense, True)
        lambda_a = self._lambda(self.params.away_attack, self.params.home_defense, False)

        score_matrix = {}
        total_prob = 0
        prob_home = prob_draw = prob_away = 0.0

        for i in range(self.params.max_goals + 1):
            for j in range(self.params.max_goals + 1):
                # Independent Poisson
                p_i = (lambda_h ** i * math.exp(-lambda_h)) / math.factorial(i)
                p_j = (lambda_a ** j * math.exp(-lambda_a)) / math.factorial(j)

                # Apply τ correction
                tau = self._tau(i, j)
                joint = p_i * p_j * tau

                score_matrix[(i, j)] = joint
                total_prob += joint

                if i > j: prob_home += joint
                elif i == j: prob_draw += joint
                else: prob_away += joint

        # Normalize
        prob_home /= total_prob
        prob_draw /= total_prob
        prob_away /= total_prob

        # Top scorelines
        top_scores = sorted(score_matrix.items(), key=lambda x: x[1], reverse=True)[:15]

        return {
            "lambda_home": round(lambda_h, 2),
            "lambda_away": round(lambda_a, 2),
            "prob_home_win": round(prob_home, 4),
            "prob_draw": round(prob_draw, 4),
            "prob_away_win": round(prob_away, 4),
            "total_probability": round(total_prob, 4),
            "rho": self.params.rho,
            "top_scorelines": [
                {"home": h, "away": a, "prob": round(p, 6)}
                for (h, a), p in top_scores
            ],
        }


# ═══════════════════════════════════════════════════════════════════════════
# §12.1 — Markov Chain Model
# ═══════════════════════════════════════════════════════════════════════════

class MarkovChainModel:
    """Match state transition model using Markov chains.

    Models game states (0-0, 1-0, 0-1, etc.) as Markov states with
    transition probabilities based on team strengths.
    """

    def __init__(self, home_goals_per_min: float = 0.025, away_goals_per_min: float = 0.018):
        self.home_lambda = home_goals_per_min
        self.away_lambda = away_goals_per_min
        self.max_goals = 8

    def simulate(self, minutes: int = 90) -> dict:
        """Run Markov chain simulation for a full match."""
        # State: (home_goals, away_goals)
        states = {}
        current = {(0, 0): 1.0}  # Start at 0-0

        for minute in range(minutes):
            next_states = {}
            dt = 1.0 / (90 - minute) if minute < 89 else 1.0

            for (hg, ag), prob in current.items():
                if prob < 1e-10:
                    continue

                # Transition rates
                rate_home = self.home_lambda * dt
                rate_away = self.away_lambda * dt
                rate_nothing = 1 - rate_home - rate_away

                if hg < self.max_goals:
                    next_states[(hg + 1, ag)] = next_states.get((hg + 1, ag), 0) + prob * rate_home
                if ag < self.max_goals:
                    next_states[(hg, ag + 1)] = next_states.get((hg, ag + 1), 0) + prob * rate_away
                next_states[(hg, ag)] = next_states.get((hg, ag), 0) + prob * rate_nothing

            current = next_states
            states[minute] = dict(current)

        # Final probabilities
        final = current
        prob_home = sum(p for (hg, ag), p in final.items() if hg > ag)
        prob_draw = sum(p for (hg, ag), p in final.items() if hg == ag)
        prob_away = sum(p for (hg, ag), p in final.items() if hg < ag)

        return {
            "prob_home_win": round(prob_home, 4),
            "prob_draw": round(prob_draw, 4),
            "prob_away_win": round(prob_away, 4),
            "expected_home_goals": round(sum(hg * p for (hg, _), p in final.items()), 2),
            "expected_away_goals": round(sum(ag * p for (_, ag), p in final.items()), 2),
            "final_states": {f"{h}-{a}": round(p, 4) for (h, a), p in sorted(final.items(), key=lambda x: x[1], reverse=True)[:10] if p > 0.001},
        }


# ═══════════════════════════════════════════════════════════════════════════
# §12.1 — Neural Network Model (simple feed-forward)
# ═══════════════════════════════════════════════════════════════════════════

class NeuralNetworkModel:
    """Simple feed-forward neural network for match prediction.

    Architecture: Input(18) → Hidden(32, ReLU) → Hidden(16, ReLU) → Output(3, Softmax)
    MVP: numpy implementation. Production: PyTorch with GPU training.
    """

    def __init__(self):
        # He initialization
        rng = np.random.RandomState(42)
        self.W1 = rng.randn(18, 32) * np.sqrt(2.0 / 18)
        self.b1 = np.zeros(32)
        self.W2 = rng.randn(32, 16) * np.sqrt(2.0 / 32)
        self.b2 = np.zeros(16)
        self.W3 = rng.randn(16, 3) * np.sqrt(2.0 / 16)
        self.b3 = np.zeros(3)

    def _relu(self, x: np.ndarray) -> np.ndarray:
        return np.maximum(0, x)

    def _softmax(self, x: np.ndarray) -> np.ndarray:
        exp_x = np.exp(x - np.max(x))
        return exp_x / exp_x.sum()

    def predict(self, features: np.ndarray) -> dict:
        """Forward pass through the network."""
        # Layer 1
        z1 = np.dot(features, self.W1) + self.b1
        a1 = self._relu(z1)

        # Layer 2
        z2 = np.dot(a1, self.W2) + self.b2
        a2 = self._relu(z2)

        # Output
        z3 = np.dot(a2, self.W3) + self.b3
        probs = self._softmax(z3)

        return {
            "home_win": round(float(probs[0]), 4),
            "draw": round(float(probs[1]), 4),
            "away_win": round(float(probs[2]), 4),
        }


# ═══════════════════════════════════════════════════════════════════════════
# §12.1 — Time Series Model (ARIMA-style form analysis)
# ═══════════════════════════════════════════════════════════════════════════

class TimeSeriesModel:
    """Time series analysis for team form and goal trends.

    Uses exponential smoothing and trend decomposition to predict
    future performance based on historical patterns.
    """

    def __init__(self, alpha: float = 0.3, beta: float = 0.1):
        self.alpha = alpha  # Level smoothing
        self.beta = beta    # Trend smoothing

    def exponential_smoothing(self, values: list[float], periods: int = 5) -> dict:
        """Holt's double exponential smoothing."""
        if not values:
            return {"forecast": [], "trend": 0}

        level = values[0]
        trend = values[1] - values[0] if len(values) > 1 else 0
        smoothed = [level]

        for i in range(1, len(values)):
            last_level = level
            level = self.alpha * values[i] + (1 - self.alpha) * (level + trend)
            trend = self.beta * (level - last_level) + (1 - self.beta) * trend
            smoothed.append(level)

        # Forecast
        forecasts = []
        for i in range(periods):
            forecasts.append(level + trend * (i + 1))

        return {
            "historical": [round(v, 2) for v in smoothed],
            "forecast": [round(v, 2) for v in forecasts],
            "trend": round(trend, 4),
            "trend_direction": "up" if trend > 0.02 else "down" if trend < -0.02 else "stable",
        }

    def goal_trend(self, goals_scored: list[int], goals_conceded: list[int]) -> dict:
        """Analyze goal scoring/conceding trends."""
        scored_forecast = self.exponential_smoothing([float(g) for g in goals_scored])
        conceded_forecast = self.exponential_smoothing([float(g) for g in goals_conceded])

        return {
            "scoring_trend": scored_forecast,
            "defense_trend": conceded_forecast,
            "net_trend": round(
                scored_forecast["trend"] - conceded_forecast["trend"], 4
            ),
        }


# ═══════════════════════════════════════════════════════════════════════════
# §12.1 — Expected Goals (xG) Model
# ═══════════════════════════════════════════════════════════════════════════

class ExpectedGoalsModel:
    """Expected Goals (xG) estimation based on shot quality proxy metrics."""

    def estimate_xg(self, shots: int, shots_on_target: int, big_chances: int,
                    possession: float, touches_in_box: int = 0) -> dict:
        """Estimate xG from shot statistics."""
        # Shot quality proxy
        shot_accuracy = shots_on_target / shots if shots > 0 else 0.3
        big_chance_rate = big_chances / shots if shots > 0 else 0.05

        # xG per shot type (literature-based)
        xg_per_shot = 0.08
        xg_per_sot = 0.28
        xg_per_big_chance = 0.38

        xg = (
            (shots - shots_on_target) * xg_per_shot +
            (shots_on_target - big_chances) * xg_per_sot +
            big_chances * xg_per_big_chance
        )

        # Possession adjustment
        xg *= 0.8 + possession / 100 * 0.4

        # Touches in box bonus
        xg += touches_in_box * 0.02

        # Non-penalty xG
        npxg = xg * 0.92

        return {
            "xg": round(max(0.1, xg), 2),
            "npxg": round(max(0.1, npxg), 2),
            "xg_per_shot": round(xg_per_shot, 3),
            "shot_conversion_expected": round(xg / shots * 100, 1) if shots > 0 else 0,
        }

    def estimate_xga(self, shots_faced: int, shots_on_target_faced: int,
                     big_chances_faced: int, clean_sheets: int, matches: int) -> dict:
        """Estimate Expected Goals Against (xGA)."""
        xga = self.estimate_xg(shots_faced, shots_on_target_faced, big_chances_faced, 50, 0)
        clean_sheet_pct = clean_sheets / matches if matches > 0 else 0

        return {
            "xga": xga["xg"],
            "xga_per_match": round(xga["xg"] / matches, 2) if matches > 0 else 0,
            "clean_sheet_pct": round(clean_sheet_pct * 100, 1),
        }


# ═══════════════════════════════════════════════════════════════════════════
# §12.1 — Expected Points (xP) Model
# ═══════════════════════════════════════════════════════════════════════════

class ExpectedPointsModel:
    """Expected Points (xP) based on xG differential."""

    def calculate_xp(self, xg_for: float, xg_against: float) -> dict:
        """Calculate expected points from xG differential.

        Based on empirical relationship: xP ≈ 3 * P(win) + 1 * P(draw)
        """
        xg_diff = xg_for - xg_against

        # Probability estimates from xG differential
        prob_win = 1.0 / (1.0 + math.exp(-xg_diff * 1.2))
        prob_draw = 0.28 * math.exp(-(xg_diff ** 2) / 2.5)
        prob_loss = 1 - prob_win - prob_draw

        xp = prob_win * 3 + prob_draw * 1

        return {
            "xg_for": round(xg_for, 2),
            "xg_against": round(xg_against, 2),
            "xg_differential": round(xg_diff, 2),
            "prob_win": round(prob_win, 4),
            "prob_draw": round(prob_draw, 4),
            "prob_loss": round(prob_loss, 4),
            "expected_points": round(xp, 2),
            "points_per_xg": round(xp / xg_for, 2) if xg_for > 0 else 0,
        }

    def season_projection(self, current_points: int, current_xg: float,
                          current_xga: float, matches_played: int,
                          total_matches: int = 38) -> dict:
        """Project end-of-season points based on xG performance."""
        remaining = total_matches - matches_played
        if remaining <= 0:
            return {"projected_total": current_points, "remaining_matches": 0}

        xp_per_match = max(0, current_points - (current_xg * 0.8) + (current_xga * 0.2)) / matches_played if matches_played > 0 else 1.5
        projected = current_points + xp_per_match * remaining

        return {
            "current_points": current_points,
            "matches_played": matches_played,
            "remaining_matches": remaining,
            "points_per_game": round(current_points / matches_played, 2) if matches_played > 0 else 0,
            "projected_total": round(projected, 1),
            "projected_ppg": round(projected / total_matches, 2),
        }
