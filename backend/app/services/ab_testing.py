"""A/B Testing framework for controlled experiments."""

import hashlib
from datetime import datetime, timezone
from enum import Enum
from typing import Optional


class ExperimentStatus(Enum):
    DRAFT = "draft"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"


class ABTesting:
    """Simple A/B testing framework.

    Production: Use LaunchDarkly, Optimizely, or Statsig.
    MVP: In-memory with deterministic bucketing.
    """

    def __init__(self):
        self.experiments: dict[str, dict] = {}

    def create_experiment(
        self,
        name: str,
        variants: list[str],
        traffic_split: Optional[list[float]] = None,
        metrics: Optional[list[str]] = None,
    ) -> dict:
        """Create a new A/B test experiment."""
        if traffic_split is None:
            traffic_split = [1.0 / len(variants)] * len(variants)

        exp = {
            "name": name,
            "variants": variants,
            "traffic_split": traffic_split,
            "metrics": metrics or ["conversion", "engagement"],
            "status": ExperimentStatus.DRAFT.value,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "results": {v: {"impressions": 0, "conversions": 0} for v in variants},
        }
        self.experiments[name] = exp
        return exp

    def start_experiment(self, name: str) -> dict:
        if name in self.experiments:
            self.experiments[name]["status"] = ExperimentStatus.RUNNING.value
        return self.experiments.get(name, {})

    def get_variant(self, experiment_name: str, user_id: str) -> str:
        """Deterministically assign user to a variant."""
        exp = self.experiments.get(experiment_name)
        if not exp or exp["status"] != ExperimentStatus.RUNNING.value:
            return "control" if "control" in exp.get("variants", []) else exp.get("variants", ["control"])[0] if exp else "control"

        # Deterministic bucketing based on user_id hash
        hash_val = int(hashlib.md5(f"{experiment_name}:{user_id}".encode()).hexdigest()[:8], 16)
        bucket = (hash_val % 10000) / 10000.0  # 0.0000 to 0.9999

        cumulative = 0
        for variant, split in zip(exp["variants"], exp["traffic_split"]):
            cumulative += split
            if bucket < cumulative:
                return variant

        return exp["variants"][-1]  # Fallback

    def record_impression(self, experiment_name: str, variant: str):
        if experiment_name in self.experiments:
            self.experiments[experiment_name]["results"][variant]["impressions"] += 1

    def record_conversion(self, experiment_name: str, variant: str):
        if experiment_name in self.experiments:
            self.experiments[experiment_name]["results"][variant]["conversions"] += 1

    def get_results(self, experiment_name: str) -> dict:
        exp = self.experiments.get(experiment_name)
        if not exp:
            return {}

        results = {}
        for variant, data in exp["results"].items():
            impressions = data["impressions"]
            conversions = data["conversions"]
            rate = (conversions / impressions * 100) if impressions > 0 else 0
            results[variant] = {
                "impressions": impressions,
                "conversions": conversions,
                "conversion_rate": round(rate, 2),
            }
        return results

    def is_significant(self, experiment_name: str, confidence: float = 0.95) -> bool:
        """Simplified significance check (z-test approximation)."""
        exp = self.experiments.get(experiment_name)
        if not exp or len(exp["variants"]) < 2:
            return False

        results = self.get_results(experiment_name)
        variants = exp["variants"]
        if len(variants) < 2:
            return False

        control = results.get(variants[0], {})
        treatment = results.get(variants[1], {})

        n1 = control.get("impressions", 0)
        n2 = treatment.get("impressions", 0)
        if n1 < 100 or n2 < 100:
            return False  # Not enough data

        p1 = control.get("conversion_rate", 0) / 100
        p2 = treatment.get("conversion_rate", 0) / 100
        pooled = (p1 * n1 + p2 * n2) / (n1 + n2)
        se = (pooled * (1 - pooled) * (1/n1 + 1/n2)) ** 0.5

        if se == 0:
            return False

        z_score = abs(p2 - p1) / se
        return z_score > 1.96  # 95% confidence


# Global instance
ab_testing = ABTesting()
