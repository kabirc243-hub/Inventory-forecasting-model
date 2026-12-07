from fastapi.testclient import TestClient
from retail_forecasting.api.main import app


client = TestClient(app)
headers = {"x-internal-api-key": "change-me"}


def test_health():
    response = client.get("/api/v1/ml/health", headers=headers)
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_invalid_forecast_input():
    response = client.post(
        "/api/v1/ml/forecast",
        headers=headers,
        json={"retailer_id": "R001", "forecast_origin_date": "2026-12-07", "horizon_days": 31},
    )
    assert response.status_code == 422
