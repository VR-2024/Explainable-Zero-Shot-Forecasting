import argparse
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import Config
from evaluation.utils.data_loader import prepare_processed_matrix, get_train_test_for_series
from evaluation.utils.metrics import compute_all_metrics
from evaluation.utils.model_registry import get_model


def load_yaml(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(description="Run robustness experiments (noise and missingness).")
    parser.add_argument("--dataset-config", default="evaluation/configs/dataset_config.yaml")
    parser.add_argument("--model-config", default="evaluation/configs/model_config.yaml")
    parser.add_argument("--noise-levels", default="0.01,0.05,0.1,0.2")
    parser.add_argument("--missing-levels", default="0.05,0.1,0.2,0.3")
    args = parser.parse_args()

    ds_cfg = load_yaml(args.dataset_config)
    model_cfg = load_yaml(args.model_config)
    enabled = model_cfg.get("enabled", {})
    models = [m for m in model_cfg.get("models", []) if enabled.get(m, True)]

    series = ds_cfg.get("series", [])[0]
    horizon = ds_cfg.get("horizons", [3])[0]
    noise_levels = [float(x) for x in args.noise_levels.split(",") if x]
    missing_levels = [float(x) for x in args.missing_levels.split(",") if x]

    out_dir = Path("evaluation/results/aggregated")
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg = Config()
    matrix = prepare_processed_matrix(args.dataset_config)
    train, test = get_train_test_for_series(matrix, series, horizon, args.dataset_config)

    rows = []
    rng = np.random.default_rng(cfg.random_seed)

    for model_name in models:
        try:
            clean_model = get_model(model_name, cfg, horizon)
            clean_model.fit(train)
            clean_pred = clean_model.predict(train, horizon)
            clean_mae = compute_all_metrics(test.iloc[:horizon].values, clean_pred, train=train.values)["mae"]
        except Exception as exc:
            rows.append({"model": model_name, "scenario": "clean", "status": "failed", "error": str(exc)})
            continue

        rows.append({"model": model_name, "scenario": "clean", "level": 0.0, "mae": clean_mae, "status": "success"})

        for lvl in noise_levels:
            noisy = train.values + rng.normal(0.0, lvl * np.std(train.values), size=len(train))
            noisy_s = pd.Series(noisy, index=train.index, name=train.name)
            try:
                model = get_model(model_name, cfg, horizon)
                model.fit(noisy_s)
                pred = model.predict(noisy_s, horizon)
                mae = compute_all_metrics(test.iloc[:horizon].values, pred, train=noisy_s.values)["mae"]
                rows.append({"model": model_name, "scenario": "noise", "level": lvl, "mae": mae, "status": "success"})
            except Exception as exc:
                rows.append({"model": model_name, "scenario": "noise", "level": lvl, "status": "failed", "error": str(exc)})

        for lvl in missing_levels:
            masked = train.copy()
            n_missing = max(1, int(len(masked) * lvl))
            idx = rng.choice(len(masked), size=n_missing, replace=False)
            masked.iloc[idx] = np.nan
            masked = masked.interpolate().ffill().bfill()
            try:
                model = get_model(model_name, cfg, horizon)
                model.fit(masked)
                pred = model.predict(masked, horizon)
                mae = compute_all_metrics(test.iloc[:horizon].values, pred, train=masked.values)["mae"]
                rows.append({"model": model_name, "scenario": "missing", "level": lvl, "mae": mae, "status": "success"})
            except Exception as exc:
                rows.append({"model": model_name, "scenario": "missing", "level": lvl, "status": "failed", "error": str(exc)})

    df = pd.DataFrame(rows)
    df.to_csv(out_dir / "robustness.csv", index=False)
    with open(out_dir / "robustness.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)


if __name__ == "__main__":
    main()
