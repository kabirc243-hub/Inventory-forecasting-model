from __future__ import annotations

import argparse
import uuid
from pathlib import Path

from retail_forecasting.data.ingestion import load_csv
from retail_forecasting.training.trainer import train_retailer_model
from retail_forecasting.registry.artifact_store import ArtifactStore
from retail_forecasting.registry.model_registry import ModelRegistry, RegistryEntry


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--retailer-id", required=True)
    parser.add_argument("--data-dir", default="data/synthetic")
    args = parser.parse_args()

    data = load_csv(Path(args.data_dir))
    result = train_retailer_model(data["sales"], args.retailer_id)
    print({"status": result["status"], "method": result["method"], "metrics": result["metrics"]})
    if result["status"] != "trained":
        return
    version = f"v{uuid.uuid4().hex[:8]}"
    store = ArtifactStore("artifacts")
    artifact = store.save(
        args.retailer_id,
        version,
        result["model"],
        {"method": result["method"], "metrics": result["metrics"], "features": result["features"]},
    )
    registry = ModelRegistry("artifacts/registry")
    registry.register(RegistryEntry(
        args.retailer_id, version, result["method"], artifact, result["metrics"], "completed"
    ))
    registry.activate(args.retailer_id, version)
    print({"artifact": artifact, "version": version})


if __name__ == "__main__":
    main()
