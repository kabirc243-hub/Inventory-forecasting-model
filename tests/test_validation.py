import pandas as pd
from retail_forecasting.data.validation import validate_sales
from retail_forecasting.data.quality import quality_flags


def test_negative_sales_removed_and_warnings_reported():
    sales = pd.DataFrame([{
        "retailer_id": "R1", "product_id": "P1", "date": "2026-01-01",
        "units_sold": -1, "units_returned": 0, "selling_price": 10,
        "data_complete": True,
    }])
    cleaned, warnings = validate_sales(sales)
    assert cleaned.empty
    assert warnings


def test_missing_and_stockout_are_not_confirmed_zeros():
    sales = pd.DataFrame([
        {"retailer_id": "R1", "product_id": "P1", "date": "2026-01-01",
         "units_sold": None, "units_returned": 0, "selling_price": 10,
         "data_complete": False, "stockout_indicator": False},
        {"retailer_id": "R1", "product_id": "P1", "date": "2026-01-02",
         "units_sold": 5, "units_returned": 0, "selling_price": 10,
         "data_complete": True, "stockout_indicator": True},
    ])
    quality = quality_flags(sales)
    assert not quality["confirmed_zero"].any()
    assert not quality.iloc[0]["usable_target"]
    assert not quality.iloc[1]["usable_target"]
