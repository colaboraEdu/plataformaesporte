"""Monte Carlo simulation for match outcome prediction."""

import math
import random
from dataclasses import dataclass
from typing import Optional


@dataclass
class MonteCarloResult:
    """Results of a Monte Carlo simulation."""
    simulations: int
    prob_home_win: float
    prob_draw: float
    prob_away_win: float

    # Goal distributions
    avg_home_goals: float
    avg_away_goals: float
    goal_distribution: dict  # {total_goals: probability}

    # Top scorelines
    top_scorelines: list[dict]  # [{home, away, count, pct}]

    # Over/Under
    prob_over_05: float
    prob_over_15: float
    prob_over_25: float
    prob_over_35: float

    # Both teams to score
    prob_btts_yes: float
    prob_btts_no: float

    # Intervals
    confidence_95_home: tuple[float, float]
    confidence_95_away: tuple[float, float]

    # Corners & Cards (simplified)
    avg_corners: float = 0
    avg_cards: float = 0


class MonteCarloSimulator:
    """Run Monte Carlo simulations for football matches."""

    def __init__(self, seed: Optional[int] = None):
        self.rng = random.Random(seed)

    def simulate_match(
        self,
        home_attack: float,
        home_defense: float,
        away_attack: float,
        away_defense: float,
        league_avg_goals: float = 2.5,
        home_advantage: float = 1.15,
        simulations: int = 10000,
    ) -> MonteCarloResult:
        """Run Monte Carlo simulation for a match.

        Args:
            home_attack: Home team attacking strength (relative to league avg, 1.0 = avg)
            home_defense: Home team defensive weakness (1.0 = avg)
            away_attack: Away team attacking strength
            away_defense: Away team defensive weakness
            league_avg_goals: League average total goals per match
            home_advantage: Home field advantage multiplier
            simulations: Number of simulations (10000, 50000, 100000)
        """
        # Calculate expected goals (lambda)
        lambda_home = (
            home_attack * away_defense * league_avg_goals / 2 * home_advantage
        )
        lambda_away = (
            away_attack * home_defense * league_avg_goals / 2
        )

        lambda_home = max(lambda_home, 0.1)
        lambda_away = max(lambda_away, 0.1)

        # Run simulations
        results = {"home_win": 0, "draw": 0, "away_win": 0}
        total_home_goals = 0
        total_away_goals = 0
        scoreline_counts: dict[tuple, int] = {}
        goal_totals: dict[int, int] = {}
        btts_yes = 0
        over_counts = {0.5: 0, 1.5: 0, 2.5: 0, 3.5: 0}
        total_corners = 0
        total_cards = 0

        home_scores = []
        away_scores = []

        for _ in range(simulations):
            # Simulate goals using Poisson distribution
            home_goals = self._poisson_sample(lambda_home)
            away_goals = self._poisson_sample(lambda_away)

            home_scores.append(home_goals)
            away_scores.append(away_goals)
            total_home_goals += home_goals
            total_away_goals += away_goals

            # Result
            if home_goals > away_goals:
                results["home_win"] += 1
            elif home_goals == away_goals:
                results["draw"] += 1
            else:
                results["away_win"] += 1

            # Scoreline
            key = (home_goals, away_goals)
            scoreline_counts[key] = scoreline_counts.get(key, 0) + 1

            # Goal totals
            total_g = home_goals + away_goals
            goal_totals[total_g] = goal_totals.get(total_g, 0) + 1

            # BTTS
            if home_goals > 0 and away_goals > 0:
                btts_yes += 1

            # Over thresholds
            for threshold in [0.5, 1.5, 2.5, 3.5]:
                if total_g > threshold:
                    over_counts[threshold] += 1

            # Corners & cards (simplified: correlated with goals)
            total_corners += max(4, self.rng.randint(6, 14) + total_g)
            total_cards += max(0, self.rng.randint(1, 7) + int(total_g * 0.8))

        # Calculate probabilities
        n = simulations
        prob_home = results["home_win"] / n
        prob_draw = results["draw"] / n
        prob_away = results["away_win"] / n

        # Goal distribution
        goal_dist = {k: round(v / n * 100, 1) for k, v in sorted(goal_totals.items()) if v / n > 0.005}

        # Top scorelines
        top_lines = sorted(scoreline_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        top_scorelines = [
            {"home": h, "away": a, "count": c, "pct": round(c / n * 100, 1)}
            for (h, a), c in top_lines
        ]

        # Confidence intervals (95%)
        home_sorted = sorted(home_scores)
        away_sorted = sorted(away_scores)
        ci_low_idx = int(n * 0.025)
        ci_high_idx = int(n * 0.975)

        return MonteCarloResult(
            simulations=n,
            prob_home_win=round(prob_home, 4),
            prob_draw=round(prob_draw, 4),
            prob_away_win=round(prob_away, 4),
            avg_home_goals=round(total_home_goals / n, 2),
            avg_away_goals=round(total_away_goals / n, 2),
            goal_distribution=goal_dist,
            top_scorelines=top_scorelines,
            prob_over_05=round(over_counts[0.5] / n, 4),
            prob_over_15=round(over_counts[1.5] / n, 4),
            prob_over_25=round(over_counts[2.5] / n, 4),
            prob_over_35=round(over_counts[3.5] / n, 4),
            prob_btts_yes=round(btts_yes / n, 4),
            prob_btts_no=round(1 - btts_yes / n, 4),
            confidence_95_home=(home_sorted[ci_low_idx], home_sorted[ci_high_idx]),
            confidence_95_away=(away_sorted[ci_low_idx], away_sorted[ci_high_idx]),
            avg_corners=round(total_corners / n, 1),
            avg_cards=round(total_cards / n, 1),
        )

    def _poisson_sample(self, lambda_val: float) -> int:
        """Generate a Poisson-distributed random number."""
        if lambda_val < 0:
            return 0
        if lambda_val > 30:
            # Normal approximation for large lambda
            return max(0, int(self.rng.gauss(lambda_val, math.sqrt(lambda_val)) + 0.5))

        L = math.exp(-lambda_val)
        k = 0
        p = 1.0
        while p > L:
            k += 1
            p *= self.rng.random()
        return k - 1
