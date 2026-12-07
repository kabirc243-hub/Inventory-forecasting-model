from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path


@dataclass
class RegistryEntry:
    retailer_id: str
    version: str
    method: str
    artifact_path: str
    metrics: dict
    status: str


class ModelRegistry:
    def __init__(self, root: str | Path = "artifacts/registry"):
        self.path = Path(root)
        self.path.mkdir(parents=True, exist_ok=True)

    def register(self, entry: RegistryEntry) -> None:
        payload = {
            "retailer_id": entry.retailer_id,
            "version": entry.version,
            "method": entry.method,
            "artifact_path": entry.artifact_path,
            "metrics": entry.metrics,
            "status": entry.status,
            "registered_at": datetime.now(timezone.utc).isoformat(),
        }
        (self.path / f"{entry.retailer_id}-{entry.version}.json").write_text(
            json.dumps(payload, indent=2), encoding="utf-8"
        )

    def activate(self, retailer_id: str, version: str) -> None:
        for path in self.path.glob(f"{retailer_id}-*.json"):
            payload = json.loads(path.read_text(encoding="utf-8"))
            payload["active"] = payload["version"] == version
            path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
