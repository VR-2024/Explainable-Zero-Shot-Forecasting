import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evaluation.utils.statistical_tests import pairwise_significance


def main():
    core_path = Path("evaluation/results/aggregated/core_benchmark.csv")
    out_dir = Path("evaluation/results/aggregated")
    out_dir.mkdir(parents=True, exist_ok=True)

    if not core_path.exists():
        raise FileNotFoundError("Run core benchmark first: missing core_benchmark.csv")

    df = pd.read_csv(core_path)
    df = df[df["status"] == "success"].copy()
    if df.empty:
        raise ValueError("No successful rows in core benchmark.")

    if "chronos-xgboost-hybrid" in set(df["model"]):
        ref = "chronos-xgboost-hybrid"
    elif "chronos-arima-hybrid" in set(df["model"]):
        ref = "chronos-arima-hybrid"
    else:
        ref = df.groupby("model")["mae"].mean().sort_values().index[0]

    error_map = {}
    for model, g in df.groupby("model"):
        errs = np.abs(g["mae"].values)
        error_map[model] = errs.tolist()

    rows = pairwise_significance(error_map, ref)
    out_df = pd.DataFrame(rows)
    out_df.to_csv(out_dir / "statistical_tests.csv", index=False)
    with open(out_dir / "statistical_tests.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)


if __name__ == "__main__":
    main()
