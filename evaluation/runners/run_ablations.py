import json
from pathlib import Path
import pandas as pd


def main():
    core_path = Path("evaluation/results/aggregated/core_benchmark.csv")
    out_dir = Path("evaluation/results/aggregated")
    out_dir.mkdir(parents=True, exist_ok=True)

    if not core_path.exists():
        raise FileNotFoundError("Run core benchmark first: missing core_benchmark.csv")

    df = pd.read_csv(core_path)
    success = df[df["status"] == "success"].copy()
    if success.empty:
        raise ValueError("No successful runs available for ablation analysis.")

    full_candidates = success[success["model"].isin(["chronos-xgboost-hybrid", "chronos-arima-hybrid", "chronos-small"])]
    if full_candidates.empty:
        baseline_row = success.groupby("model")["mae"].mean().sort_values().head(1)
        baseline_model = baseline_row.index[0]
    else:
        baseline_model = "chronos-xgboost-hybrid" if "chronos-xgboost-hybrid" in full_candidates["model"].values else full_candidates["model"].iloc[0]

    summary = success.groupby("model", as_index=False).agg(
        mae=("mae", "mean"),
        rmse=("rmse", "mean"),
        runs=("run_id", "count"),
    )

    baseline_mae = float(summary.loc[summary["model"] == baseline_model, "mae"].iloc[0])
    summary["delta_mae_vs_baseline"] = summary["mae"] - baseline_mae
    summary["baseline_model"] = baseline_model
    summary = summary.sort_values("mae")

    summary.to_csv(out_dir / "ablations.csv", index=False)
    with open(out_dir / "ablations.json", "w", encoding="utf-8") as f:
        json.dump(summary.to_dict(orient="records"), f, indent=2)


if __name__ == "__main__":
    main()
