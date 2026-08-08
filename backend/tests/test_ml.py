"""Tests for ML models."""

from app.ml.models.poisson import PoissonMatchInput, predict_goals
from app.ml.models.elo import predict_match_elo, update_elo, calculate_team_strength_index


class TestPoisson:
    def test_basic_prediction(self):
        input_data = PoissonMatchInput(
            home_attack=1.2, home_defense=0.8,
            away_attack=0.9, away_defense=1.1,
            league_avg_home_goals=1.5, league_avg_away_goals=1.0,
        )
        result = predict_goals(input_data)
        assert result.lambda_home > 0
        assert result.lambda_away > 0
        assert abs(result.prob_home_win + result.prob_draw + result.prob_away_win - 1.0) < 0.01
        assert len(result.score_matrix) > 0

    def test_over_under_sum(self):
        input_data = PoissonMatchInput(
            home_attack=1.0, home_defense=1.0,
            away_attack=1.0, away_defense=1.0,
            league_avg_home_goals=1.5, league_avg_away_goals=1.0,
        )
        result = predict_goals(input_data)
        assert abs(result.prob_over_25 + result.prob_under_25 - 1.0) < 0.01

    def test_btts_consistency(self):
        input_data = PoissonMatchInput(
            home_attack=1.5, home_defense=0.5,
            away_attack=1.5, away_defense=0.5,
            league_avg_home_goals=1.5, league_avg_away_goals=1.0,
        )
        result = predict_goals(input_data)
        assert abs(result.prob_btts_yes + result.prob_btts_no - 1.0) < 0.01


class TestElo:
    def test_even_match(self):
        result = predict_match_elo(1500, 1500)
        assert result.prob_team_a_win > result.prob_team_b_win  # Home advantage
        assert abs(result.prob_team_a_win + result.prob_draw + result.prob_team_b_win - 1.0) < 0.01

    def test_strong_favorite(self):
        result = predict_match_elo(1800, 1400)
        assert result.prob_team_a_win > 0.60

    def test_update_elo_win(self):
        new_a, new_b = update_elo(1500, 1500, 1.0, k_factor=32)
        assert new_a > 1500
        assert new_b < 1500

    def test_update_elo_draw(self):
        new_a, new_b = update_elo(1500, 1500, 0.5, k_factor=32)
        assert abs(new_a - 1500) < 16
        assert abs(new_b - 1500) < 16

    def test_strength_index(self):
        idx = calculate_team_strength_index(1700, 1500)
        assert idx > 1.0
