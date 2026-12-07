from pathlib import Path
from datetime import date
from retail_forecasting.data.ingestion import load_csv
from retail_forecasting.forecasting.predictor import generate_forecast
from retail_forecasting.models.baselines import seasonal_naive_forecast


def main() -> None:
    data = load_csv(Path("data/synthetic"))
    for retailer_id in sorted(data["sales"]["retailer_id"].unique()):
        result = generate_forecast(
            data["sales"],
            retailer_id,
            data["products"],
            {"status": "insufficient_data", "method": "seasonal-naive", "model": None},
            date(2026, 12, 7),
            30,
        )
        print(retailer_id, len(result["products"]), "products")


if __name__ == "__main__":
    main()
