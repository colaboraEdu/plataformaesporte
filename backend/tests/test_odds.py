"""Tests for odds calculation service."""

from app.services.odds_service import (
    calculate_ev, implied_probability, remove_margin_proportional,
    betvision_score, risk_level, confidence_interval,
)


class TestImpliedProbability:
    def test_basic(self):
        assert round(implied_probability(2.00), 2) == 0.50

    def test_favorite(self):
        assert round(implied_probability(1.50), 4) == 0.6667

    def test_underdog(self):
        assert round(implied_probability(4.00), 2) == 0.25


class TestMarginRemoval:
    def test_proportional(self):
        fair = remove_margin_proportional([2.00, 3.50, 3.00])
        assert abs(sum(fair) - 1.0) < 0.01

    def test_single_outcome(self):
        fair = remove_margin_proportional([2.00])
        assert abs(fair[0] - 1.0) < 0.01  # Single outcome = 100%


class TestEV:
    def test_positive_ev(self):
        result = calculate_ev(0.60, 2.00)
        assert result.expected_value_pct > 0
        assert result.is_value

    def test_negative_ev(self):
        result = calculate_ev(0.40, 2.00)
        assert result.expected_value_pct < 0
        assert not result.is_value

    def test_kelly_positive(self):
        result = calculate_ev(0.60, 2.00)
        assert result.kelly_fraction > 0


class TestBetVisionScore:
    def test_perfect_score(self):
        score = betvision_score(ev_pct=20, confidence=1.0, data_quality=100, stability=1.0, model_consensus=1.0)
        assert 85 <= score <= 100

    def test_poor_score(self):
        score = betvision_score(ev_pct=-5, confidence=0.3, data_quality=30, stability=0.3, model_consensus=0.3)
        assert score < 40


class TestRiskLevel:
    def test_low(self): assert risk_level(0.1) == "low"
    def test_moderate(self): assert risk_level(0.4) == "moderate"
    def test_high(self): assert risk_level(0.6) == "high"
    def test_very_high(self): assert risk_level(0.8) == "very_high"


class TestConfidenceInterval:
    def test_95_interval(self):
        lower, upper = confidence_interval(0.60, 100)
        assert 0.50 < lower < 0.60
        assert 0.60 < upper < 0.70
