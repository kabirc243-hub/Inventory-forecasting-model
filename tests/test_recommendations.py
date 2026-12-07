from retail_forecasting.recommendations.purchase_engine import recommend_purchase


def test_purchase_quantity_formula_and_supplier_constraints():
    result = recommend_purchase(
        {"product_id": "P1", "minimum_order_quantity": 10, "order_multiple": 5},
        [10.0] * 7,
        available_stock=40,
        incoming_stock=10,
        reserved_stock=5,
        lead_time_days=3,
    )
    assert result["inventory_position"] == 45
    assert result["raw_required_quantity"] >= 0
    assert result["recommended_purchase_quantity"] % 5 == 0
