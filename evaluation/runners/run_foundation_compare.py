import json
from pathlib import Path
import sys
import time
import argparse

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import Config
from evaluation.utils.data_loader import prepare_processed_matrix, get_train_test_for_series
from evaluation.utils.metrics import compute_all_metrics
from evaluation.utils.model_registry import get_model


DEFAULT_FOUNDATION_MODELS = ["chronos-small"]


def main():
    parser = argparse.ArgumentParser(description="Run foundation-model comparison.")
    parser.add_argument("--models", default="chronos-small", help="Comma-separated models")
    parser.add_argument("--horizons", default="3,6", help="Comma-separated horizons")
    parser.add_argument("--series", default="ChatGPT,machine learning,artificial intelligence", help="Comma-separated series names")
    args = parser.parse_args()

    out_dir = Path("evaluation/results/aggregated")
    out_dir.mkdir(parents=True, exist_ok=True)

    dataset_cfg = "evaluation/configs/dataset_config.yaml"
    matrix = prepare_processed_matrix(dataset_cfg)
    cfg = Config()
    series = [s.strip() for s in args.series.split(",") if s.strip()]
    horizons = [int(h.strip()) for h in args.horizons.split(",") if h.strip()]
    models = [m.strip() for m in args.models.split(",") if m.strip()] or DEFAULT_FOUNDATION_MODELS

    rows = []
    for model_name in models:
        for s in series:
            for h in horizons:
                run_id = f"{model_name}__{s.replace(' ', '_')}__H{h}"
                try:
                    train, test = get_train_test_for_series(matrix, s, h, dataset_cfg)
                    model = get_model(model_name, cfg, h)
                    t0 = time.perf_counter()
                    model.fit(train)
                    pred = model.predict(train, h)
                    infer_ms = (time.perf_counter() - t0) * 1000.0
                    m = compute_all_metrics(test.iloc[:h].values, pred, train=train.values)
                    rows.append(
                        {
                            "run_id": run_id,
                            "model": model_name,
                            "series": s,
                            "horizon": h,
                            "infer_time_ms": infer_ms,
                            "status": "success",
                            **m,
                        }
                    )
                except Exception as exc:
                    rows.append(
                        {
                            "run_id": run_id,
                            "model": model_name,
                            "series": s,
                            "horizon": h,
                            "status": "failed",
                            "error": str(exc),
                        }
                    )

    df = pd.DataFrame(rows)
    df.to_csv(out_dir / "foundation_compare.csv", index=False)
    with open(out_dir / "foundation_compare.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)


if __name__ == "__main__":
    main()
