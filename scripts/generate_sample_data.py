from __future__ import annotations

import argparse
from pathlib import Path
import numpy as np
import pandas as pd


def generate(output: Path, days: int = 180, seed: int = 42) -> None:
    rng = np.random.default_rng(seed)
    output.mkdir(parents=True, exist_ok=True)
    dates = pd.date_range("2026-06-11", periods=days, freq="D")
    sales_rows: list[dict] = []
    inventory_rows: list[dict] = []
    products = [
        ("P001", "Whole Milk", "Dairy", "Litre", 60.0, 42.0),
        ("P002", "Brown Bread", "Bakery", "Pack", 45.0, 28.0),
        ("P003", "Basmati Rice", "Staples", "kg", 120.0, 82.0),
    ]
    for retailer_id in ("R001", "R002"):
        for product_id, name, category, unit, price, cost in products:
            stock = 100.0
            base = 18.0 if product_id == "P001" else (12.0 if product_id == "P002" else 9.0)
            for date in dates:
                weekday_boost = 1.25 if date.weekday() >= 5 else 1.0
                demand = max(
                    0.0,
                    rng.poisson(base * weekday_boost)
                    + (8.0 if date.month == 11 else 0.0),
                )
                stockout = demand > stock
                sold = stock if stockout else demand
                if rng.random() < 0.02:
                    sold = np.nan
                damaged = float(rng.integers(0, 2))
                received = float(rng.integers(10, 35)) if date.day % 7 == 0 else 0.0
                reserved = float(rng.integers(0, 3))
                opening = stock
                sales_rows.append({
                    "retailer_id": retailer_id,
                    "product_id": product_id,
                    "date": date.strftime("%Y-%m-%d"),
                    "units_sold": sold,
                    "units_returned": float(rng.integers(0, 2)),
                    "selling_price": price,
                    "discount": 0.0,
                    "sales_status": "completed",
                    "data_complete": bool(not pd.isna(sold)),
                    "stockout_indicator": stockout,
                })
                closing = max(0.0, opening + received - (0 if pd.isna(sold) else sold) - damaged - reserved)
                inventory_rows.append({
                    "retailer_id": retailer_id,
                    "product_id": product_id,
                    "date": date.strftime("%Y-%m-%d"),
                    "opening_stock": opening,
                    "received_qty": received,
                    "closing_stock": closing,
                    "damaged_qty": damaged,
                    "reserved_stock": reserved,
                    "stockout_hours": 8.0 if stockout else 0.0,
                    "stockout_indicator": stockout,
                    "inventory_complete": True,
                })
                stock = closing

    pd.DataFrame(sales_rows).to_csv(output / "daily_sales.csv", index=False)
    pd.DataFrame(inventory_rows).to_csv(output / "inventory_daily.csv", index=False)
    pd.DataFrame([
        {"retailer_id": rid, "product_id": pid, "product_name": name,
         "sku": f"SKU-{pid}", "category": category, "unit_of_measure": unit,
         "selling_price": price, "purchase_cost": cost, "minimum_order_quantity": 10,
         "order_multiple": 5, "active": True}
        for rid in ("R001", "R002")
        for pid, name, category, unit, price, cost in products
    ]).to_csv(output / "products.csv", index=False)
    pd.DataFrame({
        "retailer_id": ["R001", "R002"],
        "date": ["2026-12-25", "2026-12-25"],
        "event_type": ["public_holiday", "public_holiday"],
        "event_name": ["Sample holiday", "Sample holiday"],
    }).to_csv(output / "calendar_events.csv", index=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/synthetic")
    parser.add_argument("--days", type=int, default=180)
    args = parser.parse_args()
    generate(Path(args.output), args.days)
