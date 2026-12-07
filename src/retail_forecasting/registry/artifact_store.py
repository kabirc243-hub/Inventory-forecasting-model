from __future__ import annotations

import json
from pathlib import Path
from typing import Any
import joblib


class ArtifactStore:
    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.models = self.root / "models"
        self.metadata = self.root / "metadata"
        self.models.mkdir(parents=True, exist_ok=True)
        self.metadata.mkdir(parents=True, exist_ok=True)

    def save(self, retailer_id: str, version: str, model: Any, metadata: dict) -> str:
        retailer_dir = self.models / retailer_id
        retailer_dir.mkdir(parents=True, exist_ok=True)
        model_path = retailer_dir / f"{version}.joblib"
        joblib.dump(model, model_path)
        metadata_path = self.metadata / f"{retailer_id}-{version}.json"
        metadata_path.write_text(json.dumps(metadata, indent=2, default=str), encoding="utf-8")
        return str(model_path)
