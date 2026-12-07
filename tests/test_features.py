import pandas as pd
from retail_forecasting.features.feature_pipeline import add_history_features


def test_history_features_use_only_prior_rows():
    sales = pd.DataFrame({
        "retailer_id": ["R1"] * 32,
        "product_id": ["P1"] * 32,
        "date": pd.date_range("2026-01-01", periods=32),
        "units_sold": list(range(32)),
    })
    featured = add_history_features(sales)
    first = featured.iloc[7]
    assert first["lag_1"] == 6
    assert first["lag_7"] == 0
