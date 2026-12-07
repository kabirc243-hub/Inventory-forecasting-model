from __future__ import annotations

import math
import pandas as pd


def calculate_safety_stock(
    daily_demand: pd.Series,
    lead_time_days: int,
    service_factor: float = 1.65,
) -> float:
    if daily_demand.empty:
        return 0.0
    return float(service_factor * daily_demand.std(ddof=1) * math.sqrt(max(lead_time_days, 1))) if len(daily_demand) > 1 else 0.0


def recommend_purchase(
    product: dict,
    predicted_daily_demand: list[float],
    available_stock: float,
    incoming_stock: float = 0.0,
    reserved_stock: float = 0.0,
    lead_time_days: int | None = None,
    existing_order_qty: float = 0.0,
) -> dict:
    if lead_time_days is None:
        raise ValueError("Supplier lead time must be supplied; no lead time was invented.")
    lead_time_days = max(0, lead_time_days)
    demand = pd.Series(predicted_daily_demand[:lead_time_days])
    safety_stock = calculate_safety_stock(demand, lead_time_days)
    demand_during_lead = float(demand.sum())
    inventory_position = available_stock + incoming_stock - reserved_stock - existing_order_qty
    raw_required = max(0.0, demand_during_lead + safety_stock - inventory_position)
    minimum = float(product.get("minimum_order_quantity", 0) or 0)
    multiple = float(product.get("order_multiple", 1) or 1)
    recommended = 0.0 if raw_required <= 0 else max(raw_required, minimum)
    if multiple > 0:
        recommended = math.ceil(recommended / multiple) * multiple
    explanation = (
        f"Inventory position = {available_stock} available + {incoming_stock} incoming "
        f"- {reserved_stock} reserved - {existing_order_qty} existing orders "
        f"= {inventory_position}. Required quantity = max(0, {demand_during_lead:.2f} "
        f"lead-time demand + {safety_stock:.2f} safety stock - {inventory_position:.2f}"
        f" inventory position) = {raw_required:.2f}. "
        f"Supplier constraint applied: minimum {minimum}, order multiple {multiple}."
    )
    return {
        "product_id": str(product["product_id"]),
        "forecast_demand_during_lead_time": demand_during_lead,
        "safety_stock": safety_stock,
        "inventory_position": inventory_position,
        "raw_required_quantity": raw_required,
        "recommended_purchase_quantity": recommended,
        "explanation": explanation,
    }
