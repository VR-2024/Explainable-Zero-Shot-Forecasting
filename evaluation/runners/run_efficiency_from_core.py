import json
from pathlib import Path

import pandas as pd


def main():
    core_path = Path("evaluation/results/aggregated/core_benchmark.csv")
    out_dir = Path("evaluation/results/aggregated")
    out_dir.mkdir(parents=True, exist_ok=True)
    if not core_path.exists():
        raise FileNotFoundError("Missing core_benchmark.csv")

    df = pd.read_csv(core_path)
    df = df[df["status"] == "success"].copy()
    if df.empty:
        raise ValueError("No successful runs in core benchmark.")

    eff = (
        df.groupby("model", as_index=False)
        .agg(
            train_time_s=("train_time_s", "mean"),
            infer_time_ms=("infer_time_ms", "mean"),
            runs=("run_id", "count"),
        )
        .sort_values("infer_time_ms")
    )
    eff["source"] = "derived_from_core_benchmark"
    eff.to_csv(out_dir / "efficiency.csv", index=False)
    with open(out_dir / "efficiency.json", "w", encoding="utf-8") as f:
        json.dump(eff.to_dict(orient="records"), f, indent=2)


if __name__ == "__main__":
    main()
