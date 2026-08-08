"""Tests for advanced ML models (§12) and MLOps pipeline (§35)."""

import pytest
from app.ml.models.advanced_models import (
    DixonColesModel, DixonColesParams, MarkovChainModel,
    NeuralNetworkModel, TimeSeriesModel,
    ExpectedGoalsModel, ExpectedPointsModel,
)
from app.ml.mlops import (
    ModelRegistry, ModelStatus, ChampionChallenger,
    ShadowDeployment, TrainingPipeline, FeatureStore,
)


class TestDixonColes:
    def test_prediction_basic(self):
        params = DixonColesParams(
            home_attack=1.2, home_defense=0.9,
            away_attack=1.0, away_defense=1.1,
        )
        model = DixonColesModel(params)
        result = model.predict()
        assert "prob_home_win" in result
        assert "prob_draw" in result
        assert "prob_away_win" in result
        assert abs(result["prob_home_win"] + result["prob_draw"] + result["prob_away_win"] - 1.0) < 0.01

    def test_rho_parameter(self):
        params = DixonColesParams(1.0, 1.0, 1.0, 1.0, rho=-0.15)
        model = DixonColesModel(params)
        result = model.predict()
        assert result["rho"] == -0.15

    def test_top_scorelines(self):
        params = DixonColesParams(1.0, 1.0, 1.0, 1.0)
        model = DixonColesModel(params)
        result = model.predict()
        assert len(result["top_scorelines"]) > 0
        assert "home" in result["top_scorelines"][0]


class TestMarkovChain:
    def test_simulation(self):
        model = MarkovChainModel(home_goals_per_min=0.025, away_goals_per_min=0.018)
        result = model.simulate(minutes=90)
        assert abs(result["prob_home_win"] + result["prob_draw"] + result["prob_away_win"] - 1.0) < 0.01
        assert result["expected_home_goals"] > 0

    def test_half_match(self):
        model = MarkovChainModel(0.02, 0.015)
        result = model.simulate(minutes=45)
        assert len(result["final_states"]) > 0


class TestNeuralNetwork:
    def test_prediction_shape(self):
        import numpy as np
        model = NeuralNetworkModel()
        features = np.random.randn(18)
        result = model.predict(features)
        assert "home_win" in result
        assert abs(result["home_win"] + result["draw"] + result["away_win"] - 1.0) < 0.01

    def test_deterministic(self):
        import numpy as np
        model = NeuralNetworkModel()
        features = np.ones(18)
        r1 = model.predict(features)
        r2 = model.predict(features)
        assert r1 == r2


class TestTimeSeries:
    def test_smoothing(self):
        model = TimeSeriesModel()
        values = [1.0, 1.2, 1.5, 1.3, 1.8, 2.0, 1.7, 2.1]
        result = model.exponential_smoothing(values)
        assert len(result["forecast"]) == 5
        assert result["trend_direction"] in ("up", "down", "stable")

    def test_goal_trend(self):
        model = TimeSeriesModel()
        result = model.goal_trend([2, 1, 3, 0, 2, 3, 1], [0, 1, 1, 2, 0, 1, 1])
        assert "net_trend" in result


class TestExpectedGoals:
    def test_xg_estimation(self):
        model = ExpectedGoalsModel()
        result = model.estimate_xg(shots=15, shots_on_target=6, big_chances=2, possession=55)
        assert result["xg"] > 0
        assert result["npxg"] > 0

    def test_xga(self):
        model = ExpectedGoalsModel()
        result = model.estimate_xga(shots_faced=12, shots_on_target_faced=4,
                                    big_chances_faced=1, clean_sheets=5, matches=10)
        assert result["clean_sheet_pct"] == 50.0


class TestExpectedPoints:
    def test_xp_calculation(self):
        model = ExpectedPointsModel()
        result = model.calculate_xp(xg_for=1.8, xg_against=1.2)
        assert 0 < result["expected_points"] < 3

    def test_season_projection(self):
        model = ExpectedPointsModel()
        result = model.season_projection(current_points=65, current_xg=52, current_xga=28,
                                         matches_played=30)
        assert result["remaining_matches"] == 8
        assert result["projected_total"] > 65


# ── §35 MLOps Tests ─────────────────────────────────────────────────────

class TestModelRegistry:
    def test_register(self):
        registry = ModelRegistry()
        entry = registry.register("poisson", "1.0.0", "/models/poisson.pkl",
                                   {"accuracy": 0.55})
        assert entry["status"] == "staging"

    def test_promote(self):
        registry = ModelRegistry()
        e1 = registry.register("poisson", "1.0.0", "/m1", {"accuracy": 0.55})
        e2 = registry.register("poisson", "1.1.0", "/m2", {"accuracy": 0.58})
        registry.promote_to_champion(e1["id"])
        champion = registry.get_champion("poisson")
        assert champion is not None
        assert champion["version"] == "1.0.0"


class TestChampionChallenger:
    def test_routing(self):
        cc = ChampionChallenger(champion_id="champ1", challenger_id="chall1", traffic_split=0.1)
        routes = [cc.route_request(f"req_{i}") for i in range(100)]
        chall_pct = sum(1 for r in routes if r == "chall1") / 100
        assert 0.05 <= chall_pct <= 0.20  # ~10% with some variance

    def test_evaluation(self):
        cc = ChampionChallenger("c1", "c2")
        result = cc.evaluate(
            {"accuracy": 0.55, "samples": 500},
            {"accuracy": 0.58, "samples": 500},
        )
        assert not result["should_promote"]  # Not enough samples


class TestShadowDeployment:
    def test_log_and_evaluate(self):
        registry = ModelRegistry()
        registry.register("test", "1.0", "/m", {"accuracy": 0.5})
        shadow = ShadowDeployment("shadow1", registry)

        assert shadow.evaluate_shadow()["status"] == "insufficient_data"

        for i in range(150):
            shadow.log_prediction(f"req_{i}",
                                  {"predicted_class": 1}, {"predicted_class": 1}, 1)

        result = shadow.evaluate_shadow()
        assert result["samples"] >= 100


class TestTrainingPipeline:
    def test_temporal_validation(self):
        pipeline = TrainingPipeline("test_model")
        data = [{"date": f"2026-0{i+1:02d}-01", "value": i} for i in range(1, 100)]
        result = pipeline.temporal_validation(data, n_splits=3)
        assert result["n_splits"] == 3
        assert len(result["folds"]) == 3

    def test_train(self):
        pipeline = TrainingPipeline("xgboost_v2")
        result = pipeline.train([1]*100, [0]*100)
        assert result["status"] == "completed"
        assert result["version"] == "v2.0"

    def test_drift_detection(self):
        pipeline = TrainingPipeline("poisson")
        result = pipeline.detect_drift(0.45, 0.55)
        assert result["drift_detected"]
        assert result["recommendation"] == "retrain"


class TestFeatureStore:
    def test_register_feature(self):
        fs = FeatureStore()
        fs.register_feature("home_elo", "float", "Home team Elo rating", "elo_service")
        assert "home_elo" in fs.features

    def test_feature_view(self):
        fs = FeatureStore()
        fs.create_feature_view("match_features", ["home_elo", "away_elo"], ["match_id"])
        assert "match_features" in fs.feature_views

    def test_serve_features(self):
        fs = FeatureStore()
        result = fs.serve_online_features("match_123", ["home_elo", "away_form"])
        assert "features" in result
        assert "home_elo" in result["features"]
