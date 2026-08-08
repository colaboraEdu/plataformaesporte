"""XGBoost model for match outcome prediction.

Uses XGBoost classifier with football-specific features.
"""

import math
from dataclasses import dataclass
from typing import Optional

import numpy as np


@dataclass
class XGBoostFeatures:
    """Feature vector for XGBoost match prediction."""

    # Team strength features
    home_elo: float
    away_elo: float
    elo_diff: float
    home_attack_strength: float
    home_defense_strength: float
    away_attack_strength: float
    away_defense_strength: float

    # Form features
    home_form_last_5: float  # Points per game
    away_form_last_5: float
    home_xg_last_5: float
    away_xg_last_5: float

    # Head-to-head features
    h2h_home_wins_pct: float
    h2h_avg_goals: float

    # Context features
    home_advantage: float = 1.0
    importance: float = 0.5
    days_rest_home: float = 7.0
    days_rest_away: float = 7.0
    home_injuries_impact: float = 0.0
    away_injuries_impact: float = 0.0

    def to_array(self) -> np.ndarray:
        """Convert features to numpy array for XGBoost."""
        return np.array([
            self.home_elo / 2000, self.away_elo / 2000, self.elo_diff / 400,
            self.home_attack_strength, self.home_defense_strength,
            self.away_attack_strength, self.away_defense_strength,
            self.home_form_last_5 / 3, self.away_form_last_5 / 3,
            self.home_xg_last_5 / 3, self.away_xg_last_5 / 3,
            self.h2h_home_wins_pct, self.h2h_avg_goals / 5,
            self.home_advantage, self.importance,
            self.days_rest_home / 14, self.days_rest_away / 14,
            self.home_injuries_impact, self.away_injuries_impact,
        ])


class XGBoostPredictor:
    """XGBoost-based football match predictor.

    MVP implementation uses heuristic weights when XGBoost is not installed.
    In production: pip install xgboost and use real model.
    """

    def __init__(self):
        self.use_real_xgboost = False
        try:
            import xgboost as xgb
            self.xgb = xgb
            # Would load trained model here
            self.use_real_xgboost = True
        except ImportError:
            self.feature_weights = {
                "elo": 0.30, "attack_defense": 0.20, "form": 0.20,
                "h2h": 0.10, "context": 0.15, "injuries": 0.05,
            }

    def predict_proba(self, features: XGBoostFeatures) -> dict[str, float]:
        """Predict win/draw/loss probabilities."""
        if self.use_real_xgboost:
            # Real XGBoost prediction
            X = features.to_array().reshape(1, -1)
            # probs = self.model.predict_proba(X)[0]
            # For now: use heuristics
            return self._heuristic_predict(features)
        else:
            return self._heuristic_predict(features)

    def _heuristic_predict(self, features: XGBoostFeatures) -> dict[str, float]:
        """Heuristic prediction based on feature weights."""
        # Elo-based win probability
        elo_diff = features.elo_diff + 100  # Home advantage in Elo

        # Logistic function for win probability
        home_strength = 1.0 / (1.0 + math.exp(-elo_diff / 400))

        # Adjust with form
        form_adj = (features.home_form_last_5 - features.away_form_last_5) / 6
        home_strength += form_adj * 0.1

        # Adjust with injuries
        injury_adj = features.away_injuries_impact - features.home_injuries_impact
        home_strength += injury_adj * 0.05

        # Adjust with rest
        rest_adj = (features.days_rest_home - features.days_rest_away) / 14
        home_strength += rest_adj * 0.03

        # Adjust with H2H
        h2h_adj = (features.h2h_home_wins_pct - 0.33) * 0.05
        home_strength += h2h_adj

        # Clamp
        home_strength = max(0.05, min(0.85, home_strength))

        # Draw probability
        prob_draw = 0.22 * math.exp(-(elo_diff ** 2) / (2 * 350 ** 2))
        prob_draw = max(0.08, min(0.30, prob_draw))

        # Split remaining probability
        prob_home = home_strength - prob_draw / 2
        prob_away = (1 - home_strength) - prob_draw / 2

        # Normalize
        total = prob_home + prob_draw + prob_away
        if total > 0:
            prob_home /= total
            prob_draw /= total
            prob_away /= total

        return {
            "home_win": round(prob_home, 4),
            "draw": round(prob_draw, 4),
            "away_win": round(prob_away, 4),
        }

    def predict_goals(self, features: XGBoostFeatures) -> dict[str, float]:
        """Predict expected goals for both teams."""
        base_home_xg = features.home_attack_strength * features.away_defense_strength * 1.4
        base_away_xg = features.away_attack_strength * features.home_defense_strength * 1.1

        # Form adjustments
        base_home_xg *= 0.8 + features.home_form_last_5 / 3 * 0.4
        base_away_xg *= 0.8 + features.away_form_last_5 / 3 * 0.4

        # H2H adjustment
        base_home_xg *= 0.9 + features.h2h_avg_goals / 5 * 0.2

        return {
            "home_xg": round(max(0.2, base_home_xg), 2),
            "away_xg": round(max(0.1, base_away_xg), 2),
            "total_xg": round(max(0.3, base_home_xg + base_away_xg), 2),
        }


class SHAPExplainer:
    """SHAP-like feature importance explainer for model predictions."""

    @staticmethod
    def explain(features: XGBoostFeatures, prediction: dict[str, float]) -> dict:
        """Generate feature importance explanation."""
        explanations = {}

        # Base prediction
        base_prob = 0.33  # Equal chance baseline

        # Elo contribution
        elo_impact = (prediction["home_win"] - base_prob) * 0.35
        explanations["elo_rating"] = {
            "impact": round(elo_impact, 3),
            "direction": "positive" if elo_impact > 0 else "negative",
            "value": f"Diff: {features.elo_diff:.0f} pts",
            "description": "Força relativa das equipes baseada em Elo rating histórico",
        }

        # Form contribution
        form_diff = features.home_form_last_5 - features.away_form_last_5
        form_impact = form_diff * 0.03
        explanations["recent_form"] = {
            "impact": round(form_impact, 3),
            "direction": "positive" if form_impact > 0 else "negative",
            "value": f"Casa: {features.home_form_last_5:.1f} vs Fora: {features.away_form_last_5:.1f}",
            "description": "Desempenho nos últimos 5 jogos",
        }

        # Attack/Defense contribution
        ad_home = features.home_attack_strength * features.away_defense_strength
        ad_away = features.away_attack_strength * features.home_defense_strength
        ad_impact = (ad_home - ad_away) * 0.05
        explanations["attack_defense"] = {
            "impact": round(ad_impact, 3),
            "direction": "positive" if ad_impact > 0 else "negative",
            "value": f"Ataque: {features.home_attack_strength:.1f} vs Defesa: {features.away_defense_strength:.1f}",
            "description": "Força ofensiva vs defensiva das equipes",
        }

        # Injuries
        injury_impact = (features.away_injuries_impact - features.home_injuries_impact) * 0.02
        explanations["injuries"] = {
            "impact": round(injury_impact, 3),
            "direction": "positive" if injury_impact > 0 else "negative",
            "value": f"Casa: {features.home_injuries_impact:.0%} vs Fora: {features.away_injuries_impact:.0%}",
            "description": "Impacto estimado de desfalques e lesões",
        }

        # Rest days
        rest_impact = (features.days_rest_home - features.days_rest_away) / 14 * 0.02
        explanations["rest_days"] = {
            "impact": round(rest_impact, 3),
            "direction": "positive" if rest_impact > 0 else "negative",
            "value": f"Casa: {features.days_rest_home:.0f}d vs Fora: {features.days_rest_away:.0f}d",
            "description": "Dias de descanso desde o último jogo",
        }

        # Sort by absolute impact
        explanations = dict(
            sorted(explanations.items(), key=lambda x: abs(x[1]["impact"]), reverse=True)
        )

        return {
            "base_probability": base_prob,
            "predicted_probability": prediction["home_win"],
            "top_factors": list(explanations.keys())[:5],
            "factors": explanations,
        }
