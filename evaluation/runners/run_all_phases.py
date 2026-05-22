"""
run_all_phases.py
Executes ALL remaining evaluation phases:
  Phase 2: H6 for all enabled models
  Phase 3: Hybrid models (H3 + H6)
  Phase 4: chronos-base (H3 + H6)
  Phase 5: Updated ablations, robustness, efficiency, statistical tests
  Phase 6: Foundation compare (H3 + H6)
Skips already-completed run_ids from checkpoint.
"""
import json, time, sys
from itertools import product
from pathlib import Path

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
from evaluation.utils.statistical_tests import pairwise_significance

# ── paths ──────────────────────────────────────────────────────────────────────
OUT       = Path("evaluation/results")
RAW       = OUT / "raw";          RAW.mkdir(parents=True, exist_ok=True)
AGG       = OUT / "aggregated";   AGG.mkdir(parents=True, exist_ok=True)
CKPT      = OUT / "checkpoints";  CKPT.mkdir(parents=True, exist_ok=True)
JSONL     = CKPT / "core_benchmark_runs.jsonl"

DS_CFG    = "evaluation/configs/dataset_config.yaml"
MODEL_CFG = "evaluation/configs/model_config.yaml"

def load_yaml(p):
    with open(p) as f: return yaml.safe_load(f)

# ── load completed run ids ─────────────────────────────────────────────────────
completed = set()
if JSONL.exists():
    for line in JSONL.read_text().splitlines():
        try:
            r = json.loads(line)
            if r.get("status") == "success":
                completed.add(r["run_id"])
        except Exception:
            pass
print(f"[resume] {len(completed)} runs already completed")

# ── config ─────────────────────────────────────────────────────────────────────
ds   = load_yaml(DS_CFG)
mcfg = load_yaml(MODEL_CFG)
enabled = mcfg.get("enabled", {})
models  = [m for m in mcfg["models"] if enabled.get(m, True)]
series  = ds["series"]
horizons = ds["horizons"]          # now [3, 6]

cfg = Config()
cfg.random_seed = 42
np.random.seed(42)

matrix = prepare_processed_matrix(DS_CFG)

# ── Phase 2-4: core benchmark grid ────────────────────────────────────────────
print("\n=== PHASE 2-4: Core Benchmark (all models × all horizons) ===")
new_rows = []

for model_name, sname, horizon in product(models, series, horizons):
    run_id = f"{model_name}__{sname.replace(' ','_')}__H{horizon}"
    if run_id in completed:
        print(f"  skip {run_id}")
        continue
    print(f"  run  {run_id}")
    try:
        train, test = get_train_test_for_series(matrix, sname, horizon, DS_CFG)
        model = get_model(model_name, cfg, horizon)
        t0 = time.perf_counter()
        model.fit(train)
        train_t = time.perf_counter() - t0
        t0 = time.perf_counter()
        pred = model.predict(train, horizon)
        infer_ms = (time.perf_counter() - t0) * 1000
        y_true = test.iloc[:horizon].values
        m = compute_all_metrics(y_true, pred, train=train.values)
        np.save(RAW / f"{run_id}_forecast.npy", pred)
        np.save(RAW / f"{run_id}_actual.npy",   y_true)
        rec = {"run_id": run_id, "model": model_name, "series": sname,
               "horizon": horizon, "train_time_s": train_t,
               "infer_time_ms": infer_ms, "status": "success",
               **m, "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}
        new_rows.append(rec)
        with open(JSONL, "a") as f: f.write(json.dumps(rec) + "\n")
        print(f"    MAE={m['mae']:.4f}  RMSE={m['rmse']:.4f}  "
              f"train={train_t:.2f}s  infer={infer_ms:.1f}ms")
    except Exception as e:
        print(f"    FAILED: {e}")
        rec = {"run_id": run_id, "model": model_name, "series": sname,
               "horizon": horizon, "status": "failed", "error": str(e),
               "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S")}
        new_rows.append(rec)
        with open(JSONL, "a") as f: f.write(json.dumps(rec) + "\n")

# merge with existing CSV
csv_path = AGG / "core_benchmark.csv"
prior = pd.read_csv(csv_path) if csv_path.exists() else pd.DataFrame()
merged = pd.concat([prior, pd.DataFrame(new_rows)], ignore_index=True)
if "run_id" in merged.columns:
    merged = merged.drop_duplicates("run_id", keep="last")
merged.to_csv(csv_path, index=False)
with open(AGG / "core_benchmark.json", "w") as f:
    json.dump(merged.to_dict("records"), f, indent=2)
print(f"\n  Core benchmark total rows: {len(merged)}")

# ── Phase 5a: Ablations ────────────────────────────────────────────────────────
print("\n=== PHASE 5a: Ablations ===")
success = merged[merged["status"] == "success"].copy()

# pick best reference model
ref_candidates = ["chronos-xgboost-hybrid", "chronos-arima-hybrid", "chronos-small"]
ref_model = next((m for m in ref_candidates if m in success["model"].values), None)
if ref_model is None:
    ref_model = success.groupby("model")["mae"].mean().sort_values().index[0]

summary = success.groupby("model", as_index=False).agg(
    mae=("mae","mean"), rmse=("rmse","mean"),
    smape=("smape","mean"), r2=("r2","mean"),
    runs=("run_id","count")
).sort_values("mae")

baseline_mae = float(summary.loc[summary["model"]==ref_model, "mae"].iloc[0])
summary["delta_mae_vs_baseline"] = summary["mae"] - baseline_mae
summary["baseline_model"] = ref_model

summary.to_csv(AGG / "ablations.csv", index=False)
with open(AGG / "ablations.json", "w") as f:
    json.dump(summary.to_dict("records"), f, indent=2)
print(f"  Ablations saved. Reference model: {ref_model}")
print(summary[["model","mae","rmse","delta_mae_vs_baseline"]].to_string(index=False))

# ── Phase 5b: Statistical tests ────────────────────────────────────────────────
print("\n=== PHASE 5b: Statistical Tests ===")
# reference = best model by mean MAE
best_model = summary.iloc[0]["model"]
error_map = {}
for model, g in success.groupby("model"):
    error_map[model] = np.abs(g["mae"].values).tolist()

rows_stat = pairwise_significance(error_map, best_model)
stat_df = pd.DataFrame(rows_stat)
stat_df.to_csv(AGG / "statistical_tests.csv", index=False)
with open(AGG / "statistical_tests.json", "w") as f:
    json.dump(rows_stat, f, indent=2)
print(f"  Statistical tests saved. Reference: {best_model}")
if not stat_df.empty:
    print(stat_df[["compared_model","dm_stat","dm_p_value","wilcoxon_p_value"]].to_string(index=False))

# ── Phase 5c: Efficiency ───────────────────────────────────────────────────────
print("\n=== PHASE 5c: Efficiency ===")
import psutil

eff_rows = []
sname0 = series[0]
h0 = horizons[0]
for model_name in models:
    try:
        train, _ = get_train_test_for_series(matrix, sname0, h0, DS_CFG)
        model = get_model(model_name, cfg, h0)
        t0 = time.perf_counter()
        model.fit(train)
        train_t = time.perf_counter() - t0
        latencies = []
        for _ in range(3):
            t0 = time.perf_counter()
            model.predict(train, h0)
            latencies.append((time.perf_counter() - t0) * 1000)
        ram_mb = psutil.Process().memory_info().rss / 1e6
        eff_rows.append({
            "model": model_name, "train_time_s": train_t,
            "infer_mean_ms": float(np.mean(latencies)),
            "infer_std_ms":  float(np.std(latencies)),
            "peak_ram_mb":   float(ram_mb), "status": "success"
        })
        print(f"  {model_name:30s}  train={train_t:.2f}s  "
              f"infer={np.mean(latencies):.1f}ms  RAM={ram_mb:.0f}MB")
    except Exception as e:
        eff_rows.append({"model": model_name, "status": "failed", "error": str(e)})
        print(f"  {model_name:30s}  FAILED: {e}")

eff_df = pd.DataFrame(eff_rows)
eff_df.to_csv(AGG / "efficiency.csv", index=False)
with open(AGG / "efficiency.json", "w") as f:
    json.dump(eff_rows, f, indent=2)

# ── Phase 5d: Robustness ───────────────────────────────────────────────────────
print("\n=== PHASE 5d: Robustness ===")
rob_rows = []
rng = np.random.default_rng(42)
train_rob, test_rob = get_train_test_for_series(matrix, series[0], h0, DS_CFG)

for model_name in models:
    try:
        m0 = get_model(model_name, cfg, h0)
        m0.fit(train_rob)
        p0 = m0.predict(train_rob, h0)
        clean_mae = compute_all_metrics(test_rob.iloc[:h0].values, p0, train=train_rob.values)["mae"]
        rob_rows.append({"model": model_name, "scenario": "clean", "level": 0.0,
                         "mae": clean_mae, "status": "success"})
    except Exception as e:
        rob_rows.append({"model": model_name, "scenario": "clean", "status": "failed", "error": str(e)})
        continue

    for lvl in [0.01, 0.05, 0.10, 0.20]:
        noisy = train_rob.values + rng.normal(0, lvl * np.std(train_rob.values), len(train_rob))
        ns = pd.Series(noisy, index=train_rob.index, name=train_rob.name)
        try:
            m = get_model(model_name, cfg, h0); m.fit(ns)
            p = m.predict(ns, h0)
            mae = compute_all_metrics(test_rob.iloc[:h0].values, p, train=ns.values)["mae"]
            rob_rows.append({"model": model_name, "scenario": "noise", "level": lvl,
                             "mae": mae, "status": "success"})
        except Exception as e:
            rob_rows.append({"model": model_name, "scenario": "noise", "level": lvl,
                             "status": "failed", "error": str(e)})

    for lvl in [0.05, 0.10, 0.20, 0.30]:
        masked = train_rob.copy()
        idx = rng.choice(len(masked), size=max(1, int(len(masked)*lvl)), replace=False)
        masked.iloc[idx] = np.nan
        masked = masked.interpolate().ffill().bfill()
        try:
            m = get_model(model_name, cfg, h0); m.fit(masked)
            p = m.predict(masked, h0)
            mae = compute_all_metrics(test_rob.iloc[:h0].values, p, train=masked.values)["mae"]
            rob_rows.append({"model": model_name, "scenario": "missing", "level": lvl,
                             "mae": mae, "status": "success"})
        except Exception as e:
            rob_rows.append({"model": model_name, "scenario": "missing", "level": lvl,
                             "status": "failed", "error": str(e)})

rob_df = pd.DataFrame(rob_rows)
rob_df.to_csv(AGG / "robustness.csv", index=False)
with open(AGG / "robustness.json", "w") as f:
    json.dump(rob_rows, f, indent=2)
print(f"  Robustness saved: {len(rob_rows)} rows")

# ── Phase 6: Foundation compare ────────────────────────────────────────────────
print("\n=== PHASE 6: Foundation Compare ===")
foundation_models = [m for m in models if "chronos" in m]
fc_rows = []
for model_name in foundation_models:
    for sname in series:
        for h in horizons:
            try:
                train, test = get_train_test_for_series(matrix, sname, h, DS_CFG)
                model = get_model(model_name, cfg, h)
                t0 = time.perf_counter()
                model.fit(train)
                pred = model.predict(train, h)
                infer_ms = (time.perf_counter() - t0) * 1000
                m = compute_all_metrics(test.iloc[:h].values, pred, train=train.values)
                fc_rows.append({"model": model_name, "series": sname, "horizon": h,
                                "infer_time_ms": infer_ms, "status": "success", **m})
                print(f"  {model_name} / {sname} / H{h}  MAE={m['mae']:.4f}")
            except Exception as e:
                fc_rows.append({"model": model_name, "series": sname, "horizon": h,
                                "status": "failed", "error": str(e)})
                print(f"  {model_name} / {sname} / H{h}  FAILED: {e}")

fc_df = pd.DataFrame(fc_rows)
fc_df.to_csv(AGG / "foundation_compare.csv", index=False)
with open(AGG / "foundation_compare.json", "w") as f:
    json.dump(fc_rows, f, indent=2)

print("\n=== ALL PHASES COMPLETE ===")
print(f"Core benchmark rows : {len(merged)}")
print(f"Successful runs     : {len(merged[merged['status']=='success'])}")
print(f"Models covered      : {sorted(merged[merged['status']=='success']['model'].unique())}")
print(f"Horizons covered    : {sorted(merged[merged['status']=='success']['horizon'].unique())}")
print(f"Raw .npy files      : {len(list(RAW.glob('*.npy')))}")
