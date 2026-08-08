"""Odds calculation service: implied probability, margin removal, EV, risk."""

import math
from dataclasses import dataclass
from typing import Optional


@dataclass
class ImpliedProbability:
    """Implied probability extracted from decimal odds."""

    raw: float  # Raw implied probability (includes margin)
    fair: float  # Fair probability after margin removal
    margin: float  # Bookmaker margin (overround)


@dataclass
class ValueAnalysis:
    """Expected Value and Value analysis for a betting selection."""

    model_probability: float  # Our estimated probability (0-1)
    implied_probability: float  # Market implied probability
    odd_decimal: float  # Best available decimal odd

    expected_value_pct: float  # EV as percentage
    expected_value_decimal: float  # EV as decimal (1.05 = 5% edge)
    edge_pct: float  # Edge over market

    is_value: bool  # True if EV > 0

    # Risk metrics
    variance: float
    risk_score: float  # 0-1, higher = riskier

    # Kelly
    kelly_fraction: float  # Optimal Kelly stake fraction


def implied_probability(odd_decimal: float) -> float:
    """Calculate implied probability from decimal odds.

    Args:
        odd_decimal: Decimal odd (e.g., 2.00)

    Returns:
        Implied probability (0-1)
    """
    if odd_decimal <= 0:
        return 0.0
    return 1.0 / odd_decimal


def remove_margin_proportional(odds: list[float]) -> list[float]:
    """Remove bookmaker margin using proportional normalization.

    This is the simplest method — divides each implied probability
    by the total overround.

    Args:
        odds: List of decimal odds for all outcomes in a market

    Returns:
        List of fair probabilities (0-1) summing to 1.0
    """
    if not odds:
        return []

    implied_probs = [1.0 / o for o in odds]
    overround = sum(implied_probs)
    margin = overround - 1.0

    if overround <= 0:
        return implied_probs

    fair_probs = [p / overround for p in implied_probs]
    return fair_probs


def remove_margin_shin(odds: list[float], max_iterations: int = 100) -> tuple[list[float], float]:
    """Remove bookmaker margin using Shin's method.

    Shin's method accounts for insider trading / information asymmetry.
    More accurate than proportional method for liquid markets.

    Reference: Shin, H. S. (1993) "Measuring the Incidence of Insider Trading"

    Args:
        odds: List of decimal odds
        max_iterations: Maximum iterations for convergence

    Returns:
        Tuple of (fair_probabilities, z_parameter)
    """
    if not odds:
        return [], 0.0

    n = len(odds)
    if n == 1:
        return [1.0], 0.0

    # Initial z estimate
    z = 0.0
    implied_probs = [1.0 / o for o in odds]

    for _ in range(max_iterations):
        # Calculate fair probabilities for current z
        fair_probs = []
        for p_implied in implied_probs:
            fair_p = math.sqrt((z ** 2 + 4 * (1 - z) * p_implied ** 2)) - z
            fair_p /= (2 * (1 - z)) if (1 - z) != 0 else (2 * 1e-10)
            fair_probs.append(fair_p)

        total = sum(fair_probs)

        if abs(total - 1.0) < 1e-6:
            break

        # Adjust z based on error
        z += (total - 1.0) * 0.1
        z = max(0.0, min(z, 0.99))

    return fair_probs, z


def calculate_ev(
    model_probability: float,
    odd_decimal: float,
    stake: float = 1.0,
) -> ValueAnalysis:
    """Calculate Expected Value and risk analysis for a bet.

    Args:
        model_probability: Our estimated true probability (0-1)
        odd_decimal: Best available decimal odd
        stake: Stake amount (default 1.0 for percentage-based)

    Returns:
        ValueAnalysis with EV, risk, and Kelly metrics
    """
    # Clamp probabilities
    model_probability = max(0.0, min(1.0, model_probability))
    implied_prob = implied_probability(odd_decimal)

    # Expected Value
    # EV = (prob_win * profit) - (prob_loss * stake)
    profit_if_win = stake * (odd_decimal - 1)
    ev_absolute = (model_probability * profit_if_win) - ((1 - model_probability) * stake)
    ev_pct = (ev_absolute / stake) * 100

    # Edge over market
    edge_pct = (model_probability - implied_prob) * 100

    is_value = ev_pct > 0

    # Variance (for binomial outcome)
    variance = model_probability * (1 - model_probability)

    # Risk score (0-1, higher = riskier)
    # Based on variance, model probability, and edge magnitude
    risk_from_variance = variance * 2  # Higher variance = higher risk
    risk_from_prob = 1 - model_probability  # Low prob = higher risk
    risk_score = (risk_from_variance + risk_from_prob) / 2
    risk_score = max(0.0, min(1.0, risk_score))

    # Kelly Criterion
    # f* = (p * (b + 1) - 1) / b
    # where p = probability, b = net odds (odd - 1)
    net_odds = odd_decimal - 1
    if net_odds > 0:
        kelly = (model_probability * (net_odds + 1) - 1) / net_odds
        kelly = max(0.0, kelly)  # Negative Kelly = don't bet
    else:
        kelly = 0.0

    return ValueAnalysis(
        model_probability=round(model_probability, 4),
        implied_probability=round(implied_prob, 4),
        odd_decimal=odd_decimal,
        expected_value_pct=round(ev_pct, 2),
        expected_value_decimal=round(1 + ev_pct / 100, 3),
        edge_pct=round(edge_pct, 2),
        is_value=is_value,
        variance=round(variance, 4),
        risk_score=round(risk_score, 2),
        kelly_fraction=round(kelly, 4),
    )


def betvision_score(
    ev_pct: float,
    confidence: float,
    data_quality: float,
    stability: float,
    model_consensus: float,
) -> float:
    """Calculate BetVision Score (0-100).

    Composite score combining multiple quality dimensions.

    Args:
        ev_pct: Expected Value as percentage
        confidence: Model confidence (0-1)
        data_quality: Data quality score (0-100)
        stability: Prediction stability (0-1)
        model_consensus: Agreement between models (0-1)

    Returns:
        BetVision Score (0-100)
    """
    # EV component: sigmoid transformation of EV%
    # EV of 0% → 0 points, EV of 20% → 100 points (capped)
    ev_score = min(100, max(0, ev_pct * 5))

    # Confidence component
    confidence_score = confidence * 100

    # Quality component
    quality_score = data_quality

    # Stability component
    stability_score = stability * 100

    # Consensus component
    consensus_score = model_consensus * 100

    # Weighted average
    weights = {
        "ev": 0.35,        # EV is most important
        "confidence": 0.25, # Model confidence
        "quality": 0.20,    # Data quality
        "stability": 0.10,  # Prediction stability
        "consensus": 0.10,  # Model agreement
    }

    score = (
        ev_score * weights["ev"]
        + confidence_score * weights["confidence"]
        + quality_score * weights["quality"]
        + stability_score * weights["stability"]
        + consensus_score * weights["consensus"]
    )

    return round(min(100, max(0, score)), 1)


def risk_level(risk_score: float) -> str:
    """Convert risk score (0-1) to risk level label.

    Args:
        risk_score: Risk score (0-1)

    Returns:
        Risk level: 'low', 'moderate', 'high', 'very_high'
    """
    if risk_score < 0.25:
        return "low"
    elif risk_score < 0.50:
        return "moderate"
    elif risk_score < 0.75:
        return "high"
    else:
        return "very_high"


def confidence_interval(
    probability: float,
    sample_size: int = 100,
    z_score: float = 1.96,
) -> tuple[float, float]:
    """Calculate Wilson confidence interval for a probability.

    Args:
        probability: Estimated probability (0-1)
        sample_size: Effective sample size
        z_score: Z-score for confidence level (1.96 = 95%)

    Returns:
        Tuple of (lower_bound, upper_bound)
    """
    if sample_size <= 0:
        return probability, probability

    p = max(0.001, min(0.999, probability))
    z2 = z_score ** 2

    denominator = 1 + z2 / sample_size
    center = (p + z2 / (2 * sample_size)) / denominator
    margin = z_score * math.sqrt(
        (p * (1 - p) / sample_size + z2 / (4 * sample_size ** 2)) / denominator
    )

    return (
        round(max(0.0, center - margin), 4),
        round(min(1.0, center + margin), 4),
    )
