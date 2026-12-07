# Model Explanation

## Regression formulation

Demand forecasting is a regression problem because the target is a non-negative numeric quantity: units sold per product per day. The model estimates each target day from lagged sales, rolling summaries, calendar values, and product context.

## CatBoost

CatBoost is a gradient-boosted decision-tree method that learns nonlinear relationships by fitting successive trees to residual errors. It is benchmarked here against Random Forest and a seasonal-naive baseline.

## Lag and rolling features

Lag features encode observed demand from earlier days. Rolling averages summarize recent demand without looking ahead. Each lag and rolling feature is shifted or otherwise calculated from observations available before the prediction date.

## Multi-horizon forecasting

The service returns 30 daily values plus 7-, 15-, and 30-day totals and averages. For the trained model, future recursive features are rebuilt one day at a time from observed history and earlier predicted values. Predicted values are never used as observed targets.

## Chronological validation

Random splitting would allow a model to learn from future observations. Training therefore uses earlier rows and validates on later rows. Rolling-origin backtesting remains a future enhancement for more rigorous multiple-origin evaluation.

## Leakage

Data leakage occurs when future or unavailable information enters a feature or target. Lag and rolling features are shifted; future model predictions are kept separate from observations.

## Stockout and missing data

A stockout means recorded sales may be censored by available inventory. Missing data means the retailer did not report. Confirmed zeros require both a complete report and zero units sold. The system preserves original observations, identifies censoring, and excludes stockout observations from uncensored target sets where possible.

## Metrics

- MAE: average absolute unit error.
- RMSE: square-root of average squared error; penalizes larger mistakes.
- WAPE: absolute error divided by actual demand; not defined as a finite ratio when actual total demand is zero.
- Forecast bias: mean of predicted minus actual; positive values tend to overforecast and negative values tend to underforecast.

## Champion selection

The champion is selected only on held-out chronological MAE. The result for synthetic data is not evidence of real retail accuracy.
