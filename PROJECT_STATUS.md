# Project Status

## Implemented and tested

- Python 3.12 virtual environment and editable package.
- Synthetic multi-retailer data generation.
- Sales, inventory, duplicate, missing, negative-value, stockout, and quality checks.
- Calendar, lag, rolling, and EWMA feature engineering.
- Seasonal-naive baseline.
- CatBoost and Random Forest benchmarking.
- Chronological train/test split.
- MAE, RMSE, WAPE, and bias metrics.
- 30-day recursive ML forecasts and 7/15/30 aggregations.
- Local tenant-specific artifact and registry storage.
- Purchase recommendation formula module.
- SQLite-backed persistent training-job status.
- Internal-key authenticated FastAPI health, training, status, and forecast endpoints.
- Automated pytest suite.

## Actual synthetic evaluation

- R001: champion Random Forest; MAE 1.6179, RMSE 3.7259, WAPE 0.6544, bias -0.2871.
- R002: champion Random Forest; MAE 1.2172, RMSE 2.6259, WAPE 0.5654, bias -0.0008.
- CatBoost ran as a benchmark but did not win on these synthetic held-out splits.
- These values describe synthetic pipeline behavior, not real-world accuracy.

## Implemented but not fully tested

- PostgreSQL schema migration.
- Persistent forecast-run retrieval.
- Pooled-model mode.
- Full rolling-origin backtesting and horizon/category reports.
- XGBoost benchmark execution.
- External calendar/product event ingestion.

## Requires PostgreSQL or external services

- Production tables and repositories.
- Persistent forecast-run storage.
- Cloud artifact storage.
- Durable external production job queue.

## Requires real retailer data

- Training acceptance thresholds.
- Production model champion.
- Product-level reliability claims.
- Supplier lead times, incoming orders, storage capacity, and expiry-based recommendations.

## Future improvements

- Direct multi-horizon CatBoost models.
- Stockout demand imputation only when a defensible censoring model is available.
- Real rolling-origin backtesting.
- Model drift monitoring and rollback automation.
- Migration runner and PostgreSQL repositories.
- Cloud object-store artifact backend.
