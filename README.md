# Smart Retail Inventory Demand Forecasting

This project provides a backend-integration-ready Python subsystem for 30-day retail demand forecasting and purchase recommendations. It does not implement customer classification.

## Requirements

- Python 3.12 is used in this workspace because 3.11 was not installed and 3.14 is not supported by the pinned scientific stack.
- PostgreSQL is required for production persistence.
- The development/CSV mode does not require PostgreSQL.

## Setup

```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -e ".[test]"
Copy-Item .env.example .env
```

Generate and validate synthetic development data:

```powershell
.\\.venv\\Scripts\\python.exe .\scripts\generate_sample_data.py --output data/synthetic --days 180
.\\.venv\\Scripts\\python.exe .\scripts\validate_data.py
```

Synthetic data is for pipeline verification only and must not be used to claim real-world model accuracy.

## Training

```powershell
.\\.venv\\Scripts\\python.exe .\scripts\train_model.py --retailer-id R001
.\\.venv\\Scripts\\python.exe .\scripts\generate_forecasts.py
```

Training uses a chronological split, never a random split. The candidate models are CatBoost and Random Forest in the current implementation. The champion is selected using MAE on held-out chronological observations. The seasonal-naive baseline is used for cold start. XGBoost is included as a dependency but is not yet a benchmark implementation.

## Start the API

```powershell
.\\.venv\\Scripts\\python.exe -m uvicorn retail_forecasting.api.main:app --host 127.0.0.1 --port 8000
```

All endpoints require `x-internal-api-key`. Set `ML_INTERNAL_API_KEY` in `.env`; the backend must authenticate users and authorize retailers.

## API

- `GET /api/v1/ml/health`
- `POST /api/v1/ml/train`
- `GET /api/v1/ml/train/{job_id}`
- `POST /api/v1/ml/forecast`
- `GET /api/v1/ml/forecast/{run_id}` (PostgreSQL-backed retrieval is pending)

Example:

```json
{
  "retailer_id": "R001",
  "forecast_origin_date": "2026-12-07",
  "horizon_days": 30
}
```

## PostgreSQL

Set `DATABASE_URL` in `.env` and apply `src/retail_forecasting/database/migrations/001_inventory_forecasting.sql` with `psql`. The migration defines retailer-isolated products, sales, inventory, calendar events, and model registry tables. The CSV mode remains available for local verification.

## Purchase recommendations

The recommendation formula is:

`Inventory Position = Available + Incoming - Reserved - Existing Orders`

`Required = max(0, Lead-Time Demand + Safety Stock - Inventory Position)`

Supplier constraints use the supplied minimum order quantity and order multiple. The engine does not invent lead time or expiry; missing supplier configuration produces an explicit limitation instead of a fabricated recommendation.

## Tests

```powershell
.\\.venv\\Scripts\\python.exe -m pytest
```
