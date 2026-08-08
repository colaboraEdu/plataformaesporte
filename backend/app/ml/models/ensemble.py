"""Ensemble model with stacking, blending, and weighted voting."""

import math
from dataclasses import dataclass
from typing import Optional

import numpy as np


@dataclass
class ModelWeight:
    """Weight configuration for a single model in the ensemble."""
    name: str
    weight: float  # Base weight
    performance_score: float  # Recent accuracy/Brier score
    market_weight: float = 1.0  # Weight multiplier per market
    recency_factor: float = 1.0  # Recent performance boost


class EnsemblePredictor:
    """Combine multiple model predictions using stacking/blending."""

    def __init__(self):
        self.models: dict[str, ModelWeight] = {}

    def add_model(self, name: str, base_weight: float = 1.0,
                  performance: float = 0.5, market_weight: float = 1.0):
        """Register a model in the ensemble."""
        self.models[name] = ModelWeight(
            name=name,
            weight=base_weight,
            performance_score=performance,
            market_weight=market_weight,
        )

    def weighted_average(self, predictions: dict[str, float]) -> float:
        """Simple weighted average of model predictions."""
        if not predictions:
            return 0.5

        total_weight = 0
        weighted_sum = 0

        for model_name, prob in predictions.items():
            if model_name in self.models:
                w = self.models[model_name].weight
                w *= self.models[model_name].performance_score
                w *= self.models[model_name].market_weight
                total_weight += w
                weighted_sum += prob * w

        return weighted_sum / total_weight if total_weight > 0 else 0.5

    def stacking_predict(self, base_predictions: dict[str, float],
                         meta_weights: Optional[dict[str, float]] = None) -> float:
        """Stacking: use a meta-model (logistic regression weights) on top of base models."""
        if meta_weights is None:
            # Default: trust more confident models
            meta_weights = {}
            for name in base_predictions:
                w = self.models.get(name, ModelWeight(name=name, weight=1.0, performance_score=0.5))
                meta_weights[name] = w.performance_score

        # Apply meta-model (simplified as weighted sum with sigmoid)
        logit = 0
        for name, prob in base_predictions.items():
            w = meta_weights.get(name, 1.0)
            logit += w * math.log(prob / (1 - prob)) if 0 < prob < 1 else 0

        return 1.0 / (1.0 + math.exp(-logit))

    def blending_predict(self, predictions: dict[str, float],
                         holdout_weights: dict[str, float]) -> float:
        """Blending: use weights learned from holdout validation."""
        total_w = sum(holdout_weights.get(n, 0) for n in predictions)
        if total_w == 0:
            return self.weighted_average(predictions)

        return sum(
            predictions[n] * holdout_weights.get(n, 0)
            for n in predictions
        ) / total_w

    def voting_predict(self, predictions: dict[str, float],
                       threshold: float = 0.5) -> tuple[float, float]:
        """Majority voting with confidence."""
        votes = sum(1 for p in predictions.values() if p > threshold)
        total = len(predictions)
        confidence = votes / total if total > 0 else 0.5

        # Weighted by vote ratio
        if votes > total / 2:
            prob = 0.5 + (confidence - 0.5) * 0.5
        else:
            prob = 0.5 - (0.5 - confidence) * 0.5

        return prob, confidence

    def consensus_score(self, predictions: dict[str, float]) -> float:
        """Measure agreement between models (0-1)."""
        if len(predictions) < 2:
            return 1.0

        values = list(predictions.values())
        mean = sum(values) / len(values)
        variance = sum((v - mean) ** 2 for v in values) / len(values)
        std_dev = variance ** 0.5

        # Low std_dev = high consensus
        consensus = max(0, 1 - std_dev * 3)
        return round(consensus, 4)


class PlattCalibration:
    """Platt scaling for probability calibration."""

    def __init__(self, a: float = 1.0, b: float = 0.0):
        """Initialize with Platt parameters.

        P_calibrated = 1 / (1 + exp(-(a * logit + b)))
        where logit = log(p / (1-p))
        """
        self.a = a
        self.b = b

    def calibrate(self, probability: float) -> float:
        """Apply Platt scaling to calibrate a probability."""
        if probability <= 0:
            return 0.001
        if probability >= 1:
            return 0.999

        logit = math.log(probability / (1 - probability))
        calibrated_logit = self.a * logit + self.b
        return 1.0 / (1.0 + math.exp(-calibrated_logit))

    @staticmethod
    def fit(predictions: list[float], outcomes: list[int]) -> "PlattCalibration":
        """Fit Platt scaling parameters using simple logistic regression.

        In production, use sklearn's LogisticRegression.
        For MVP: use heuristic based on mean calibration error.
        """
        if len(predictions) < 10 or len(outcomes) < 10:
            return PlattCalibration()

        # Calculate calibration error
        errors = [p - o for p, o in zip(predictions, outcomes)]
        mean_error = sum(errors) / len(errors)

        # Adjust a and b based on error
        a = 1.0 - mean_error * 2  # If overconfident (positive error), reduce a
        b = -mean_error  # Shift to correct bias

        return PlattCalibration(a=max(0.5, min(2.0, a)), b=max(-2.0, min(2.0, b)))


class BrierScoreCalculator:
    """Calculate Brier Score and related calibration metrics."""

    @staticmethod
    def brier_score(predictions: list[float], outcomes: list[int]) -> float:
        """Brier Score = mean((p - o)^2). Lower is better."""
        if not predictions:
            return 0.5
        return sum((p - o) ** 2 for p, o in zip(predictions, outcomes)) / len(predictions)

    @staticmethod
    def log_loss(predictions: list[float], outcomes: list[int]) -> float:
        """Logarithmic loss. Lower is better."""
        if not predictions:
            return 1.0
        eps = 1e-15
        return -sum(
            o * math.log(max(p, eps)) + (1 - o) * math.log(max(1 - p, eps))
            for p, o in zip(predictions, outcomes)
        ) / len(predictions)

    @staticmethod
    def expected_calibration_error(
        predictions: list[float], outcomes: list[int], n_bins: int = 10
    ) -> float:
        """Expected Calibration Error (ECE). Lower is better."""
        if not predictions:
            return 1.0

        bins = [[] for _ in range(n_bins)]
        for p, o in zip(predictions, outcomes):
            bin_idx = min(int(p * n_bins), n_bins - 1)
            bins[bin_idx].append((p, o))

        ece = 0
        for bin_data in bins:
            if not bin_data:
                continue
            avg_pred = sum(p for p, _ in bin_data) / len(bin_data)
            avg_outcome = sum(o for _, o in bin_data) / len(bin_data)
            ece += (len(bin_data) / len(predictions)) * abs(avg_pred - avg_outcome)

        return ece
