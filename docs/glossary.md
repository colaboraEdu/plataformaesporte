# BetVision AI — Glossary

## A
**API Key**: Token for programmatic API access. Format: `bv_<hex>`.
**Arbitrage**: Risk-free profit from odds discrepancies between bookmakers.

## B
**Backtesting**: Testing a strategy on historical data to evaluate performance.
**BetVision Score**: Composite 0-100 metric combining EV, confidence, data quality, stability, and model consensus.
**Brier Score**: Measure of prediction calibration. Lower = better. Range: 0-1.
**BTTS**: Both Teams To Score. Market predicting if both teams will score.

## C
**Calibration**: How well predicted probabilities match actual outcomes.
**Champion/Challenger**: Deployment pattern where new model (challenger) competes against production model (champion).
**CLV**: Closing Line Value. Difference between odds taken and closing odds.
**CSV**: Comma-Separated Values export format.

## D
**Decimal Odds**: European odds format. 2.00 = even money (50% implied probability).
**Dixon-Coles**: Statistical model for football scores with low-score correlation (1997).
**Drawdown**: Peak-to-trough decline in bankroll value. Measured as percentage.

## E
**Edge**: Advantage over the market. Positive when model probability > implied probability.
**Elo Rating**: System for calculating relative skill levels. 1500 = average, +100 = home advantage.
**Ensemble**: Combining multiple models for better predictions.
**EV**: Expected Value. (Probability × Profit) - (Probability × Loss). Usually expressed as %.

## F
**Feature Engineering**: Creating predictive variables from raw data.
**Feature Store**: Centralized repository for ML features (Feast-compatible).

## H
**H2H**: Head-to-Head. Historical matchups between two teams.
**Hermes Agent**: AI chat assistant integrated into the platform.
**HPA**: Horizontal Pod Autoscaler. Kubernetes auto-scaling.

## I
**Implied Probability**: Probability derived from odds. `1 / decimal_odd`.

## K
**Kelly Criterion**: Optimal stake sizing formula. `f* = (p × b - q) / b`.

## M
**Margin (Overround)**: Bookmaker's profit margin built into odds. `sum(1/odds) - 1`.
**MLOps**: Machine Learning Operations. Managing ML model lifecycle.
**Monte Carlo**: Simulation method using repeated random sampling.

## O
**Odds**: Price offered by bookmaker for an outcome.
**Over/Under**: Market predicting total goals above/below a threshold.

## P
**Platt Scaling**: Method for calibrating predicted probabilities.
**Poisson Distribution**: Probability distribution for count data (goals).
**PWA**: Progressive Web App. Installable web application.

## R
**RBAC**: Role-Based Access Control. 5 tiers: visitor, free, premium, analyst, admin.
**ROI**: Return on Investment. `(Profit / Total_Staked) × 100`.
**RPO**: Recovery Point Objective. Maximum acceptable data loss.
**RTO**: Recovery Time Objective. Maximum acceptable downtime.

## S
**SHAP**: SHapley Additive exPlanations. ML model interpretability method.
**Sharpe Ratio**: Risk-adjusted return metric. Higher = better risk/reward.
**Shin's Method**: Advanced margin removal accounting for insider trading.
**SLO**: Service Level Objective. Internal performance target.
**SLA**: Service Level Agreement. External commitment to customers.
**Stacking**: Ensemble method using meta-model on top of base models.
**Stake**: Amount risked on a bet.

## V
**Value**: When model probability > implied probability. Positive EV opportunity.
**VAR**: Video Assistant Referee. Can affect match outcomes.
**VPAT**: Voluntary Product Accessibility Template. WCAG compliance document.

## W
**Webhook**: HTTP callback for real-time event notifications.
**WebSocket**: Full-duplex communication protocol for real-time updates.

## X
**xG**: Expected Goals. Quality of chances created.
**xGA**: Expected Goals Against. Quality of chances conceded.
**xP**: Expected Points. Points a team "should" have based on performances.
**XLSX**: Microsoft Excel spreadsheet format.

## Y
**Yield**: `(Profit / Initial_Bankroll) × 100`. Different from ROI.
