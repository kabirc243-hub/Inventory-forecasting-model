from datetime import date
from typing import Literal
from pydantic import BaseModel, Field


class TrainingRequest(BaseModel):
    retailer_id: str = Field(min_length=1, max_length=100)
    reason: str = "manual_retraining"


class TrainingResponse(BaseModel):
    job_id: str
    retailer_id: str
    status: Literal["queued", "running", "completed", "failed"]


class ForecastRequest(BaseModel):
    retailer_id: str = Field(min_length=1, max_length=100)
    forecast_origin_date: date
    horizon_days: int = Field(default=30, ge=1, le=30)


class DailyPrediction(BaseModel):
    date: str
    predicted_demand: float


class ProductForecast(BaseModel):
    retailer_id: str
    product_id: str
    product_name: str
    forecast_status: str
    forecast_method: str
    historical_7_day_average: float
    historical_15_day_average: float
    historical_30_day_average: float
    predicted_7_day_total: float
    predicted_15_day_total: float
    predicted_30_day_total: float
    predicted_7_day_average: float
    predicted_15_day_average: float
    predicted_30_day_average: float
    daily_predictions: list[DailyPrediction]
    data_quality_warnings: list[str]


class ForecastResponse(BaseModel):
    run_id: str
    retailer_id: str
    model_version: str
    forecast_origin_date: str
    horizon_days: int
    forecast_method: str
    forecast_status: str
    products: list[ProductForecast]
    purchase_recommendations: list[dict] = []
