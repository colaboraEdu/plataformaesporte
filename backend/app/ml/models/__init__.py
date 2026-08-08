"""ML models package — §12 complete."""

from app.ml.models.poisson import PoissonMatchInput, PoissonPrediction, predict_goals
from app.ml.models.elo import EloResult, calculate_team_strength_index, predict_match_elo, update_elo
from app.ml.models.ensemble import (
    EnsemblePredictor, PlattCalibration, BrierScoreCalculator, ModelWeight,
)
from app.ml.models.xgboost_model import XGBoostFeatures, XGBoostPredictor, SHAPExplainer
from app.ml.models.lightgbm_model import (
    GradientBoostingFeatures, LightGBMPredictor, CatBoostPredictor,
)
from app.ml.models.advanced_models import (
    DixonColesModel, DixonColesParams, MarkovChainModel,
    NeuralNetworkModel, TimeSeriesModel,
    ExpectedGoalsModel, ExpectedPointsModel,
)

__all__ = [
    # Poisson
    "PoissonMatchInput", "PoissonPrediction", "predict_goals",
    # Elo
    "EloResult", "calculate_team_strength_index", "predict_match_elo", "update_elo",
    # Ensemble
    "EnsemblePredictor", "PlattCalibration", "BrierScoreCalculator", "ModelWeight",
    # XGBoost
    "XGBoostFeatures", "XGBoostPredictor", "SHAPExplainer",
    # LightGBM / CatBoost
    "GradientBoostingFeatures", "LightGBMPredictor", "CatBoostPredictor",
    # Advanced (§12 complete)
    "DixonColesModel", "DixonColesParams", "MarkovChainModel",
    "NeuralNetworkModel", "TimeSeriesModel",
    "ExpectedGoalsModel", "ExpectedPointsModel",
]
