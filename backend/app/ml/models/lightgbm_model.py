"""LightGBM and CatBoost model stubs for football prediction.

§12 - Modelos Estatísticos e de Machine Learning
Implements LightGBM and CatBoost gradient boosting predictors.
"""

import math
from dataclasses import dataclass
from typing import Optional


@dataclass
class GradientBoostingFeatures:
    """Features optimized for gradient boosting models."""

    # Team strength
    home_elo: float; away_elo: float; elo_diff: float

    # Attack/Defense indices
    home_attack_idx: float; home_defense_idx: float
    away_attack_idx: float; away_defense_idx: float

    # Form (last 5/10/20 matches)
    home_form_5: float; away_form_5: float
    home_form_10: float; away_form_10: float

    # Goals
    home_goals_scored_avg: float; home_goals_conceded_avg: float
    away_goals_scored_avg: float; away_goals_conceded_avg: float

    # xG
    home_xg_avg: float = 1.4; away_xg_avg: float = 1.2
    home_xga_avg: float = 1.1; away_xga_avg: float = 1.3

    # Set pieces
    home_corners_avg: float = 5.0; away_corners_avg: float = 4.5
    home_cards_avg: float = 2.0; away_cards_avg: float = 2.2

    # Context
    days_rest_home: float = 7.0; days_rest_away: float = 7.0
    distance_traveled_km: float = 0.0
    importance: float = 0.5
    is_derby: float = 0.0
    home_injuries: int = 0; away_injuries: int = 0

    # H2H
    h2h_home_wins: int = 0; h2h_draws: int = 0; h2h_away_wins: int = 0
    h2h_total_goals: float = 2.5

    # Market
    home_odd_avg: float = 2.0; draw_odd_avg: float = 3.5; away_odd_avg: float = 3.0
    odd_movement_pct: float = 0.0


class LightGBMPredictor:
    """LightGBM-based football predictor.

    MVP: heuristic implementation. Production: pip install lightgbm + trained model.
    """

    def __init__(self):
        self.use_real_model = False
        try:
            import lightgbm as lgb
            self.lgb = lgb
            self.use_real_model = True
        except ImportError:
            pass

        # Heuristic feature importance (from typical trained models)
        self.feature_importance = {
            "elo_diff": 0.22, "home_attack_idx": 0.12, "away_defense_idx": 0.10,
            "home_form_5": 0.08, "away_form_5": 0.07, "home_xg_avg": 0.06,
            "away_xga_avg": 0.05, "h2h_home_wins": 0.05, "importance": 0.04,
            "days_rest_home": 0.04, "home_injuries": 0.03, "odd_movement_pct": 0.03,
            "others": 0.11,
        }

    def predict_proba(self, features: GradientBoostingFeatures) -> dict[str, float]:
        """Predict win/draw/loss probabilities."""
        if self.use_real_model:
            # Production: self.model.predict(X)
            return self._heuristic(features)
        return self._heuristic(features)

    def _heuristic(self, f: GradientBoostingFeatures) -> dict[str, float]:
        """Gradient boosting heuristic — non-linear feature interactions."""

        # Base logistic from Elo with non-linear boost
        elo_advantage = f.elo_diff + 100  # Home field
        base = 1.0 / (1.0 + math.exp(-elo_advantage / 380))

        # LightGBM-style tree interaction: form × attack strength
        form_attack_home = f.home_form_5 * f.home_attack_idx * 0.08
        form_attack_away = f.away_form_5 * f.away_attack_idx * 0.06
        base += (form_attack_home - form_attack_away)

        # xG interaction (non-linear)
        xg_diff = (f.home_xg_avg - f.away_xga_avg) - (f.away_xg_avg - f.home_xga_avg)
        base += xg_diff * 0.07

        # H2H boost
        h2h_total = f.h2h_home_wins + f.h2h_draws + f.h2h_away_wins
        if h2h_total > 0:
            h2h_boost = (f.h2h_home_wins / h2h_total - 0.33) * 0.06
            base += h2h_boost

        # Derby factor
        if f.is_derby > 0.5:
            base -= (base - 0.5) * 0.15  # Reduce favorite advantage in derbies

        # Injury impact (non-linear)
        injury_penalty = (f.away_injuries * 0.015 - f.home_injuries * 0.012)
        base += injury_penalty

        # Travel fatigue
        if f.distance_traveled_km > 500:
            base += 0.03  # Home advantage increase

        # Rest advantage
        rest_diff = (f.days_rest_home - f.days_rest_away) / 7
        base += rest_diff * 0.02

        # Clamp
        base = max(0.05, min(0.88, base))

        # Draw probability (peaks when evenly matched)
        prob_draw = 0.23 * math.exp(-(elo_advantage ** 2) / (2 * 340 ** 2))
        prob_draw = max(0.08, min(0.31, prob_draw))

        prob_home = base - prob_draw / 2
        prob_away = (1 - base) - prob_draw / 2

        total = prob_home + prob_draw + prob_away
        return {"home_win": round(prob_home/total, 4), "draw": round(prob_draw/total, 4), "away_win": round(prob_away/total, 4)}


class CatBoostPredictor:
    """CatBoost-based football predictor.

    CatBoost excels with categorical features (league, team, referee, weather).
    MVP: heuristic. Production: pip install catboost + trained model.
    """

    def __init__(self):
        self.use_real_model = False
        try:
            import catboost
            self.cb = catboost
            self.use_real_model = True
        except ImportError:
            pass

    def predict_proba(self, features: GradientBoostingFeatures) -> dict[str, float]:
        """Predict with CatBoost-style ordered boosting."""
        lgb = LightGBMPredictor()
        base = lgb._heuristic(features)

        # CatBoost-specific: ordered target encoding effect
        # Add slight regularization (reduces overfitting vs LightGBM)
        home = base["home_win"] * 0.97 + 0.015
        draw = base["draw"] * 1.02
        away = base["away_win"] * 0.98 + 0.01

        total = home + draw + away
        return {"home_win": round(home/total, 4), "draw": round(draw/total, 4), "away_win": round(away/total, 4)}

    def predict_over_under(self, features: GradientBoostingFeatures) -> dict[str, float]:
        """Predict Over/Under probabilities."""
        total_xg = (features.home_xg_avg + features.away_xg_avg) * 0.95
        h2h_factor = features.h2h_total_goals / 2.5 if features.h2h_total_goals > 0 else 1.0
        expected_goals = total_xg * h2h_factor * (1 + features.importance * 0.15)

        # Poisson-based probabilities
        import math
        prob_over_25 = 1 - sum(
            math.exp(-expected_goals) * (expected_goals ** k) / math.factorial(k)
            for k in range(3)
        )
        prob_over_15 = 1 - sum(
            math.exp(-expected_goals) * (expected_goals ** k) / math.factorial(k)
            for k in range(2)
        )

        return {
            "expected_goals": round(expected_goals, 2),
            "over_15": round(prob_over_15, 4),
            "over_25": round(prob_over_25, 4),
            "under_15": round(1 - prob_over_15, 4),
            "under_25": round(1 - prob_over_25, 4),
        }
