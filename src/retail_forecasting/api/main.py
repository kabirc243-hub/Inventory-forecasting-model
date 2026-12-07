from __future__ import annotations

import sqlite3
import threading
import uuid
import json
import joblib
from datetime import date
from pathlib import Path
from fastapi import Depends, FastAPI, Header, HTTPException

from config.settings import settings
from retail_forecasting.api.schemas import (
    ForecastRequest,
    ForecastResponse,
    TrainingRequest,
    TrainingResponse,
)
from retail_forecasting.data.ingestion import load_csv
from retail_forecasting.forecasting.predictor import generate_forecast
from retail_forecasting.training.trainer import train_retailer_model
from retail_forecasting.registry.artifact_store import ArtifactStore
from retail_forecasting.registry.model_registry import ModelRegistry, RegistryEntry

app = FastAPI(title=settings.app_name, version="0.1.0")
JOBS_DB = Path(settings.artifact_dir) / "jobs.sqlite3"
JOB_LOCK = threading.Lock()


def require_internal_key(x_internal_api_key: str | None = Header(default=None)) -> None:
    if x_internal_api_key != settings.ml_internal_api_key:
        raise HTTPException(status_code=401, detail="Missing or invalid internal API key")


def job_connection() -> sqlite3.Connection:
    JOBS_DB.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(JOBS_DB)
    connection.execute(
        "CREATE TABLE IF NOT EXISTS jobs (job_id TEXT PRIMARY KEY, retailer_id TEXT, status TEXT, detail TEXT)"
    )
    return connection


def load_data() -> dict:
    return load_csv(settings.data_dir / "synthetic")


def load_active_model(retailer_id: str) -> dict:
    registry_dir = Path(settings.artifact_dir) / "registry"
    if not registry_dir.exists():
        return {"status": "insufficient_data", "method": "seasonal-naive", "model": None}
    for path in registry_dir.glob(f"{retailer_id}-*.json"):
        payload = json.loads(path.read_text(encoding="utf-8"))
        if payload.get("active"):
            model = joblib.load(payload["artifact_path"])
            return {
                "status": "trained",
                "method": payload["method"],
                "model": model,
                "metrics": payload["metrics"],
            }
    return {"status": "insufficient_data", "method": "seasonal-naive", "model": None}


@app.get("/api/v1/ml/health")
def health(_: None = Depends(require_internal_key)):
    synthetic = load_csv(settings.data_dir / "synthetic")
    return {
        "status": "ok",
        "environment": settings.app_env,
        "data_backend": settings.data_backend,
        "data_available": bool(len(synthetic["sales"])),
        "database_configured": bool(settings.database_url),
    }


@app.post("/api/v1/ml/train", response_model=TrainingResponse)
def train(request: TrainingRequest, _: None = Depends(require_internal_key)):
    job_id = f"training-job-{uuid.uuid4().hex[:12]}"
    with JOB_LOCK:
        connection = job_connection()
        connection.execute(
            "INSERT INTO jobs(job_id, retailer_id, status, detail) VALUES (?, ?, ?, ?)",
            (job_id, request.retailer_id, "queued", "Scheduled training job"),
        )
        connection.commit()
        connection.close()
    thread = threading.Thread(
        target=_run_training,
        args=(job_id, request.retailer_id),
        daemon=True,
    )
    thread.start()
    return TrainingResponse(job_id=job_id, retailer_id=request.retailer_id, status="queued")


def _run_training(job_id: str, retailer_id: str) -> None:
    def update(status: str, detail: str) -> None:
        connection = job_connection()
        connection.execute(
            "UPDATE jobs SET status=?, detail=? WHERE job_id=?",
            (status, detail, job_id),
        )
        connection.commit()
        connection.close()

    update("running", "Training personalized or cold-start candidate")
    try:
        data = load_data()
        info = train_retailer_model(
            data["sales"], retailer_id, settings.min_personalized_history_days
        )
        if info["status"] == "trained":
            version = f"v{uuid.uuid4().hex[:8]}"
            store = ArtifactStore(settings.artifact_dir)
            path = store.save(
                retailer_id,
                version,
                info["model"],
                {"method": info["method"], "metrics": info["metrics"]},
            )
            registry = ModelRegistry(settings.artifact_dir / "registry")
            registry.register(RegistryEntry(
                retailer_id, version, info["method"], path, info["metrics"], "completed"
            ))
            registry.activate(retailer_id, version)
            detail = f"Completed {info['method']} with MAE {info['metrics']['mae']:.4f}"
        else:
            detail = "Insufficient reliable history; baseline remains active"
        update("completed", detail)
    except Exception as exc:
        update("failed", str(exc))


@app.get("/api/v1/ml/train/{job_id}")
def training_status(job_id: str, _: None = Depends(require_internal_key)):
    connection = job_connection()
    row = connection.execute(
        "SELECT retailer_id, status, detail FROM jobs WHERE job_id=?", (job_id,)
    ).fetchone()
    connection.close()
    if not row:
        raise HTTPException(status_code=404, detail="Training job not found")
    return {"job_id": job_id, "retailer_id": row[0], "status": row[1], "detail": row[2]}


@app.post("/api/v1/ml/forecast", response_model=ForecastResponse)
def forecast(request: ForecastRequest, _: None = Depends(require_internal_key)):
    data = load_data()
    if data["sales"].empty:
        raise HTTPException(status_code=503, detail="No sales data is configured")
    retailer_sales = data["sales"][data["sales"]["retailer_id"] == request.retailer_id]
    if retailer_sales.empty:
        raise HTTPException(status_code=404, detail="Retailer not found")
    info = load_active_model(request.retailer_id)
    forecast_payload = generate_forecast(
        data["sales"],
        request.retailer_id,
        data["products"],
        info,
        request.forecast_origin_date,
        request.horizon_days,
    )
    run_id = f"forecast-{uuid.uuid4().hex[:12]}"
    return ForecastResponse(
        run_id=run_id,
        retailer_id=request.retailer_id,
        model_version="v-not-registered" if info["status"] != "trained" else "v-unpersisted-live",
        forecast_origin_date=forecast_payload["forecast_origin_date"],
        horizon_days=request.horizon_days,
        forecast_method=forecast_payload["forecast_method"],
        forecast_status=forecast_payload["forecast_status"],
        products=forecast_payload["products"],
    )


@app.get("/api/v1/ml/forecast/{run_id}")
def forecast_retrieval(run_id: str, _: None = Depends(require_internal_key)):
    raise HTTPException(
        status_code=501,
        detail="Persistent forecast-run retrieval requires PostgreSQL; not implemented with CSV development mode",
    )
