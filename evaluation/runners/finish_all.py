"""
finish_all.py — Complete the entire evaluation in one run.
Fixes: removes failed checkpoints, re-runs lightgbm/seasonal-naive/chronos H6,
then runs all post-processing and generates the final results report.
"""
import json, time, sys, re
from itertools import product
from pathlib import Path

import numpy as np
import pandas as pd
import psutil
import yaml

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.config import Config
from evaluation.utils.data_loader import prepare_processed_matrix, get_train_test_for_series
from evaluation.utils.metrics import compute_all_metrics
from evaluation.utils.model_registry import get_model
from evaluation.utils.statistical_tests import pairwise_significance

OUT   = Path("evaluation/results")
RAW   = OUT / "raw";         RAW.mkdir(parents=True, exist_ok=True)
AGG   = OUT / "aggregated";  AGG.mkdir(parents=True, exist_ok=True)
CKPT  = OUT / "checkpoints"; CKPT.mkdir(parents=True, exist_ok=True)
JSONL = CKPT / "core_benchmark_runs.jsonl"
DS    = "evaluation/configs/dataset_config.yaml"
MC    = "evaluation/configs/model_config.yaml"

def load_yaml(p):
    with open(p) as f: return yaml.safe_load(f)

# ── Step 1: rebuild checkpoint — keep only successes ──────────────────────────
print("=== Step 1: Rebuild checkpoint (remove failed runs) ===")
good, bad = [], []
if JSONL.exists():
    for line in JSONL.read_text().splitlines():
        try:
            r = json.loads(line)
            if r.get("status") == "success":
                good.append(r)
            else:
                bad.append(r.get("run_id","?"))
        except Exception:
            pass
print(f"  Keeping {len(good)} successful, removing {len(bad)} failed runs")
if bad:
    print(f"  Removed: {bad[:10]}{'...' if len(bad)>10 else ''}")
with open(JSONL, "w") as f:
    for r in good:
        f.write(json.dumps(r) + "\n")
completed = {r["run_id"] for r in good}

# ── Step 2: run missing model×series×horizon combinations ─────────────────────
print("\n=== Step 2: Run missing combinations ===")
ds   = load_yaml(DS)
mcfg = load_yaml(MC)
enabled = mcfg.get("enabled", {})
models  = [m for m in mcfg["models"] if enabled.get(m, True)]
series  = ds["series"]
horizons = ds["horizons"]

cfg = Config(); cfg.random_seed = 42; np.random.seed(42)
matrix = prepare_processed_matrix(DS)
new_rows = []

for model_name, sname, horizon in product(models, series, horizons):
    run_id = f"{model_name}__{sname.replace(' ','_')}__H{horizon}"
    if run_id in completed:
        print(f"  skip  {run_id}")
        continue
    print(f"  run   {run_id}")
    try:
        train, test = get_train_test_for_series(matrix, sname, horizon, DS)
        model = get_model(model_name, cfg, horizon)
        t0 = time.perf_counter(); model.fit(train); train_t = time.perf_counter()-t0
        t0 = time.perf_counter(); pred = model.predict(train, horizon)
        infer_ms = (time.perf_counter()-t0)*1000
        y_true = test.iloc[:horizon].values
        m = compute_all_metrics(y_true, pred, train=train.values)
        np.save(RAW/f"{run_id}_forecast.npy", pred)
        np.save(RAW/f"{run_id}_actual.npy",   y_true)
        rec = {"run_id":run_id,"model":model_name,"series":sname,"horizon":horizon,
               "train_time_s":train_t,"infer_time_ms":infer_ms,"status":"success",
               **m,"timestamp":time.strftime("%Y-%m-%dT%H:%M:%S")}
        new_rows.append(rec)
        with open(JSONL,"a") as f: f.write(json.dumps(rec)+"\n")
        print(f"    MAE={m['mae']:.4f}  RMSE={m['rmse']:.4f}  infer={infer_ms:.0f}ms")
    except Exception as e:
        print(f"    FAILED: {e}")
        rec = {"run_id":run_id,"model":model_name,"series":sname,"horizon":horizon,
               "status":"failed","error":str(e),"timestamp":time.strftime("%Y-%m-%dT%H:%M:%S")}
        new_rows.append(rec)
        with open(JSONL,"a") as f: f.write(json.dumps(rec)+"\n")

# merge CSV
csv_path = AGG/"core_benchmark.csv"
prior = pd.read_csv(csv_path) if csv_path.exists() else pd.DataFrame()
# drop old failed rows for models we just re-ran
if not prior.empty and "run_id" in prior.columns:
    prior = prior[prior["status"]=="success"]
merged = pd.concat([prior, pd.DataFrame([r for r in new_rows if r["status"]=="success"])], ignore_index=True)
if "run_id" in merged.columns:
    merged = merged.drop_duplicates("run_id", keep="last")
merged.to_csv(csv_path, index=False)
with open(AGG/"core_benchmark.json","w") as f:
    json.dump(merged.to_dict("records"), f, indent=2)
success = merged[merged["status"]=="success"].copy()
print(f"\n  Core benchmark: {len(merged)} total rows, {len(success)} successful")
print(f"  Models: {sorted(success['model'].unique())}")
print(f"  Horizons: {sorted(success['horizon'].unique())}")

# ── Step 3: Ablations ─────────────────────────────────────────────────────────
print("\n=== Step 3: Ablations ===")
ref_candidates = ["chronos-xgboost-hybrid","chronos-arima-hybrid","chronos-small"]
ref_model = next((m for m in ref_candidates if m in success["model"].values), None)
if ref_model is None:
    ref_model = success.groupby("model")["mae"].mean().sort_values().index[0]

summary = success.groupby("model", as_index=False).agg(
    mae=("mae","mean"), rmse=("rmse","mean"), smape=("smape","mean"),
    r2=("r2","mean"), mase=("mase","mean"), runs=("run_id","count")
).sort_values("mae")
baseline_mae = float(summary.loc[summary["model"]==ref_model,"mae"].iloc[0])
summary["delta_mae_vs_baseline"] = summary["mae"] - baseline_mae
summary["pct_improvement"] = ((baseline_mae - summary["mae"]) / baseline_mae * 100).round(2)
summary["baseline_model"] = ref_model
summary.to_csv(AGG/"ablations.csv", index=False)
with open(AGG/"ablations.json","w") as f:
    json.dump(summary.to_dict("records"), f, indent=2)
print(summary[["model","mae","rmse","delta_mae_vs_baseline","pct_improvement","runs"]].to_string(index=False))

# ── Step 4: Statistical tests ─────────────────────────────────────────────────
print("\n=== Step 4: Statistical Tests ===")
best_model = summary.iloc[0]["model"]
error_map = {}
for model, g in success.groupby("model"):
    error_map[model] = np.abs(g["mae"].values).tolist()
rows_stat = pairwise_significance(error_map, best_model)
stat_df = pd.DataFrame(rows_stat)
stat_df.to_csv(AGG/"statistical_tests.csv", index=False)
with open(AGG/"statistical_tests.json","w") as f:
    json.dump(rows_stat, f, indent=2)
print(f"  Reference: {best_model}")
if not stat_df.empty:
    print(stat_df[["compared_model","dm_stat","dm_p_value","wilcoxon_p_value"]].to_string(index=False))

# ── Step 5: Efficiency ────────────────────────────────────────────────────────
print("\n=== Step 5: Efficiency ===")
eff_rows = []
sname0, h0 = series[0], horizons[0]
for model_name in models:
    try:
        train, _ = get_train_test_for_series(matrix, sname0, h0, DS)
        model = get_model(model_name, cfg, h0)
        t0 = time.perf_counter(); model.fit(train); train_t = time.perf_counter()-t0
        lats = []
        for _ in range(3):
            t0 = time.perf_counter(); model.predict(train, h0)
            lats.append((time.perf_counter()-t0)*1000)
        ram = psutil.Process().memory_info().rss/1e6
        eff_rows.append({"model":model_name,"train_time_s":train_t,
                         "infer_mean_ms":float(np.mean(lats)),"infer_std_ms":float(np.std(lats)),
                         "peak_ram_mb":float(ram),"status":"success"})
        print(f"  {model_name:30s}  train={train_t:.2f}s  infer={np.mean(lats):.1f}ms  RAM={ram:.0f}MB")
    except Exception as e:
        eff_rows.append({"model":model_name,"status":"failed","error":str(e)})
        print(f"  {model_name:30s}  FAILED: {e}")
pd.DataFrame(eff_rows).to_csv(AGG/"efficiency.csv", index=False)
with open(AGG/"efficiency.json","w") as f: json.dump(eff_rows, f, indent=2)

# ── Step 6: Robustness ────────────────────────────────────────────────────────
print("\n=== Step 6: Robustness ===")
rob_rows = []
rng = np.random.default_rng(42)
train_r, test_r = get_train_test_for_series(matrix, series[0], h0, DS)
noise_levels   = [0.01, 0.05, 0.10, 0.20]
missing_levels = [0.05, 0.10, 0.20, 0.30]

for model_name in models:
    try:
        m0 = get_model(model_name, cfg, h0); m0.fit(train_r)
        p0 = m0.predict(train_r, h0)
        clean_mae = compute_all_metrics(test_r.iloc[:h0].values, p0, train=train_r.values)["mae"]
        rob_rows.append({"model":model_name,"scenario":"clean","level":0.0,"mae":clean_mae,"status":"success"})
    except Exception as e:
        rob_rows.append({"model":model_name,"scenario":"clean","status":"failed","error":str(e)}); continue

    for lvl in noise_levels:
        noisy = train_r.values + rng.normal(0, lvl*np.std(train_r.values), len(train_r))
        ns = pd.Series(noisy, index=train_r.index, name=train_r.name)
        try:
            m = get_model(model_name, cfg, h0); m.fit(ns)
            mae = compute_all_metrics(test_r.iloc[:h0].values, m.predict(ns,h0), train=ns.values)["mae"]
            rob_rows.append({"model":model_name,"scenario":"noise","level":lvl,"mae":mae,"status":"success"})
        except Exception as e:
            rob_rows.append({"model":model_name,"scenario":"noise","level":lvl,"status":"failed","error":str(e)})

    for lvl in missing_levels:
        masked = train_r.copy()
        idx = rng.choice(len(masked), size=max(1,int(len(masked)*lvl)), replace=False)
        masked.iloc[idx] = np.nan
        masked = masked.interpolate().ffill().bfill()
        try:
            m = get_model(model_name, cfg, h0); m.fit(masked)
            mae = compute_all_metrics(test_r.iloc[:h0].values, m.predict(masked,h0), train=masked.values)["mae"]
            rob_rows.append({"model":model_name,"scenario":"missing","level":lvl,"mae":mae,"status":"success"})
        except Exception as e:
            rob_rows.append({"model":model_name,"scenario":"missing","level":lvl,"status":"failed","error":str(e)})

rob_df = pd.DataFrame(rob_rows)
rob_df.to_csv(AGG/"robustness.csv", index=False)
with open(AGG/"robustness.json","w") as f: json.dump(rob_rows, f, indent=2)
print(f"  Robustness: {len(rob_rows)} rows for {rob_df['model'].nunique()} models")

# ── Step 7: Foundation compare ────────────────────────────────────────────────
print("\n=== Step 7: Foundation Compare ===")
foundation = [m for m in models if "chronos" in m]
fc_rows = []
for model_name in foundation:
    for sname in series:
        for h in horizons:
            try:
                train, test = get_train_test_for_series(matrix, sname, h, DS)
                model = get_model(model_name, cfg, h)
                t0 = time.perf_counter(); model.fit(train)
                pred = model.predict(train, h); infer_ms=(time.perf_counter()-t0)*1000
                m = compute_all_metrics(test.iloc[:h].values, pred, train=train.values)
                fc_rows.append({"model":model_name,"series":sname,"horizon":h,
                                "infer_time_ms":infer_ms,"status":"success",**m})
                print(f"  {model_name}/{sname}/H{h}  MAE={m['mae']:.4f}")
            except Exception as e:
                fc_rows.append({"model":model_name,"series":sname,"horizon":h,
                                "status":"failed","error":str(e)})
                print(f"  {model_name}/{sname}/H{h}  FAILED: {e}")
pd.DataFrame(fc_rows).to_csv(AGG/"foundation_compare.csv", index=False)
with open(AGG/"foundation_compare.json","w") as f: json.dump(fc_rows, f, indent=2)

# ── Step 8: Print final summary ───────────────────────────────────────────────
print("\n" + "="*60)
print("ALL PHASES COMPLETE")
print("="*60)
print(f"Core benchmark rows (success): {len(success)}")
print(f"Models: {sorted(success['model'].unique())}")
print(f"Horizons: {sorted(success['horizon'].unique())}")
print(f"Raw .npy files: {len(list(RAW.glob('*.npy')))}")
print(f"\nTop 5 models by mean MAE:")
print(summary[["model","mae","rmse","runs"]].head(5).to_string(index=False))
