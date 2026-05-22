import argparse
import json
import time
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import psutil
import yaml

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import Config
from evaluation.utils.data_loader import prepare_processed_matrix, get_train_test_for_series
from evaluation.utils.model_registry import get_model


def load_yaml(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(description="Run model efficiency benchmarks.")
    parser.add_argument("--dataset-config", default="evaluation/configs/dataset_config.yaml")
    parser.add_argument("--model-config", default="evaluation/configs/model_config.yaml")
    parser.add_argument("--n-runs", type=int, default=3)
    args = parser.parse_args()

    ds_cfg = load_yaml(args.dataset_config)
    model_cfg = load_yaml(args.model_config)
    enabled = model_cfg.get("enabled", {})
    models = [m for m in model_cfg.get("models", []) if enabled.get(m, True)]
    series = ds_cfg.get("series", [])
    horizon = ds_cfg.get("horizons", [3])[0]

    out_dir = Path("evaluation/results/aggregated")
    out_dir.mkdir(parents=True, exist_ok=True)

    cfg = Config()
    matrix = prepare_processed_matrix(args.dataset_config)
    rows = []

    for model_name in models:
        sname = series[0]
        try:
            train, _ = get_train_test_for_series(matrix, sname, horizon, args.dataset_config)
            model = get_model(model_name, cfg, horizon)

            t0 = time.perf_counter()
            model.fit(train)
            train_time = time.perf_counter() - t0

            latencies = []
            for _ in range(args.n_runs):
                t0 = time.perf_counter()
                _ = model.predict(train, horizon)
                latencies.append((time.perf_counter() - t0) * 1000.0)

            mem_mb = psutil.Process().memory_info().rss / 1e6
            rows.append(
                {
                    "model": model_name,
                    "series": sname,
                    "horizon": horizon,
                    "train_time_s": train_time,
                    "infer_mean_ms": float(np.mean(latencies)),
                    "infer_std_ms": float(np.std(latencies)),
                    "peak_ram_mb": float(mem_mb),
                    "status": "success",
                }
            )
        except Exception as exc:
            rows.append({"model": model_name, "status": "failed", "error": str(exc)})

    df = pd.DataFrame(rows)
    df.to_csv(out_dir / "efficiency.csv", index=False)
    with open(out_dir / "efficiency.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)


if __name__ == "__main__":
    main()
