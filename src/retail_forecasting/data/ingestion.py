from __future__ import annotations

from pathlib import Path
import pandas as pd


def load_csv(directory: str | Path, sales_file: str = "daily_sales.csv",
             inventory_file: str = "inventory_daily.csv",
             products_file: str = "products.csv",
             events_file: str = "calendar_events.csv") -> dict[str, pd.DataFrame]:
    root = Path(directory)
    result: dict[str, pd.DataFrame] = {}
    for name, filename in (
        ("sales", sales_file), ("inventory", inventory_file),
        ("products", products_file), ("events", events_file),
    ):
        path = root / filename
        result[name] = pd.read_csv(path) if path.exists() else pd.DataFrame()
    return result
