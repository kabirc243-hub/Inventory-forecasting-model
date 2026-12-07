from pathlib import Path
import pandas as pd
from retail_forecasting.data.ingestion import load_csv
from retail_forecasting.data.validation import validate_sales, validate_inventory
from retail_forecasting.data.quality import quality_flags


def main() -> None:
    data = load_csv(Path("data/synthetic"))
    sales, sales_warnings = validate_sales(data["sales"])
    inventory, inventory_warnings = validate_inventory(data["inventory"])
    quality = quality_flags(sales, inventory)
    print("sales_rows", len(sales))
    print("duplicate_rows", int(sales.duplicated(["retailer_id", "product_id", "date"]).sum()))
    print("stockout_rows", int(quality["stockout_censored"].sum()))
    print("missing_sales_rows", int(quality["units_sold"].isna().sum()))
    for warning in sales_warnings + inventory_warnings:
        print("WARNING:", warning)


if __name__ == "__main__":
    main()
