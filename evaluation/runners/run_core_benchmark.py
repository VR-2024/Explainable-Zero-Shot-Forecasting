import argparse
import json
import time
from itertools import product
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
from evaluation.utils.logging_utils import setup_logger
from evaluation.utils.metrics import compute_all_metrics
from evaluation.utils.model_registry import get_model


def load_yaml(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def main():
    parser = argparse.ArgumentParser(description="Run core benchmark evaluation grid.")
    parser.add_argument("--dataset-config", default="evaluation/configs/dataset_config.yaml")
    parser.add_argument("--model-config", default="evaluation/configs/model_config.yaml")
    parser.add_argument("--experiment-config", default="evaluation/configs/experiment_config.yaml")
    parser.add_argument("--max-runs", type=int, default=None)
    args = parser.parse_args()

    ds_cfg = load_yaml(args.dataset_config)
    model_cfg = load_yaml(args.model_config)
    exp_cfg = load_yaml(args.experiment_config)

    output_dir = Path(exp_cfg.get("output_dir", "evaluation/results"))
    raw_dir = output_dir / "raw"
    agg_dir = output_dir / "aggregated"
    log_dir = output_dir / "logs"
    checkpoints_dir = output_dir / "checkpoints"
    for p in (raw_dir, agg_dir, log_dir):
        p.mkdir(parents=True, exist_ok=True)
    checkpoints_dir.mkdir(parents=True, exist_ok=True)

    logger = setup_logger("core_benchmark", str(log_dir / "core_benchmark.log"))
    logger.info("Starting core benchmark runner")
    per_run_jsonl = checkpoints_dir / "core_benchmark_runs.jsonl"
    completed_run_ids = set()
    if per_run_jsonl.exists():
        with open(per_run_jsonl, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    row = json.loads(line)
                    if row.get("status") == "success" and row.get("run_id"):
                        completed_run_ids.add(row["run_id"])
                except Exception:
                    continue

    series = ds_cfg.get("series", [])
    horizons = ds_cfg.get("horizons", [3, 6])
    enabled = model_cfg.get("enabled", {})
    models = [m for m in model_cfg.get("models", []) if enabled.get(m, True)]

    max_runs = args.max_runs
    if max_runs is None:
        max_runs = exp_cfg.get("core_benchmark", {}).get("max_runs", None)

    cfg = Config()
    cfg.random_seed = int(exp_cfg.get("seed", 42))
    np.random.seed(cfg.random_seed)

    processed = prepare_processed_matrix(args.dataset_config)
    all_results = []

    run_count = 0
    for model_name, series_name, horizon in product(models, series, horizons):
        if max_runs is not None and run_count >= max_runs:
            break
        run_id = f"{model_name}__{series_name.replace(' ', '_')}__H{horizon}"
        if run_id in completed_run_ids:
            logger.info(f"Skipping completed run: {run_id}")
            continue
        logger.info(f"Running {run_id}")

        try:
            train, test = get_train_test_for_series(processed, series_name, horizon, args.dataset_config)
            model = get_model(model_name, cfg, horizon)

            t0 = time.perf_counter()
            model.fit(train)
            train_time_s = time.perf_counter() - t0

            t0 = time.perf_counter()
            forecast = model.predict(train, horizon)
            infer_time_ms = (time.perf_counter() - t0) * 1000.0

            y_true = test.iloc[:horizon].values
            metrics = compute_all_metrics(y_true, forecast, train=train.values)

            np.save(raw_dir / f"{run_id}_forecast.npy", forecast)
            np.save(raw_dir / f"{run_id}_actual.npy", y_true)

            record = {
                "run_id": run_id,
                "model": model_name,
                "series": series_name,
                "horizon": horizon,
                "train_time_s": train_time_s,
                "infer_time_ms": infer_time_ms,
                "status": "success",
                **metrics,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
            }
            all_results.append(record)

            with open(per_run_jsonl, "a", encoding="utf-8") as f:
                f.write(json.dumps(record) + "\n")

            logger.info(
                f"Done {run_id} | MAE={record['mae']:.4f} RMSE={record['rmse']:.4f} "
                f"train={train_time_s:.2f}s infer={infer_time_ms:.2f}ms"
            )
        except Exception as exc:
            logger.exception(f"Failed {run_id}: {exc}")
            all_results.append(
                {
                    "run_id": run_id,
                    "model": model_name,
                    "series": series_name,
                    "horizon": horizon,
                    "status": "failed",
                    "error": str(exc),
                    "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S"),
                }
            )

            with open(per_run_jsonl, "a", encoding="utf-8") as f:
                f.write(json.dumps(all_results[-1]) + "\n")

        run_count += 1

    df = pd.DataFrame(all_results)
    prior_df = pd.DataFrame()
    csv_path = agg_dir / "core_benchmark.csv"
    if csv_path.exists():
        try:
            prior_df = pd.read_csv(csv_path)
        except Exception:
            prior_df = pd.DataFrame()

    merged = pd.concat([prior_df, df], ignore_index=True)
    if "run_id" in merged.columns:
        merged = merged.drop_duplicates(subset=["run_id"], keep="last")

    merged.to_csv(csv_path, index=False)
    with open(agg_dir / "core_benchmark.json", "w", encoding="utf-8") as f:
        json.dump(merged.to_dict(orient="records"), f, indent=2)

    logger.info(f"Core benchmark finished with {len(df)} new runs.")
    logger.info(f"Total stored runs: {len(merged)}")
    logger.info(f"Saved results to {csv_path}")


if __name__ == "__main__":
    main()
