# -*- coding: utf-8 -*-
"""
Full 7-Stage Pipeline Test -- Keyword: Claude
Horizons: 3, 6, 12 months | Source: All (Trends + arXiv + GitHub + Funding + Jobs)
"""

import sys, time, warnings
import pandas as pd
import numpy as np
warnings.filterwarnings("ignore")

sys.path.insert(0, ".")

from src.config import Config
from src.pipeline import AIAdoptionForecaster

# ── Config ────────────────────────────────────────────────────────────────────
config = Config()
config.data.trends_keywords         = ["Claude"]
config.model.horizons               = [3, 6, 12]
config.model.chronos_num_samples    = 20
config.model.chronos_context_length = 64
config.device                       = "cpu"
config.results_dir                  = "results/claude_test"

D1 = "=" * 70
D2 = "-" * 70

def banner(t):  print(f"\n{D1}\n  {t}\n{D1}")
def section(t): print(f"\n{D2}\n  {t}\n{D2}")

banner("CLAUDE KEYWORD -- FULL 7-STAGE PIPELINE TEST")
print(f"  Keyword  : Claude")
print(f"  Horizons : 3, 6, 12 months")
print(f"  Sources  : Trends + arXiv + GitHub + Funding + Jobs")
print(f"  Model    : Chronos T5-Small (zero-shot)")
print(D1)

total_start = time.time()
f = AIAdoptionForecaster(config)

# ── STAGE 1 ───────────────────────────────────────────────────────────────────
section("STAGE 1 -- DATA INGESTION")
t = time.time()
raw_dfs = f.stage_1_data_ingestion()
print(f"  [OK] Completed in {time.time()-t:.2f}s")
for name, df in raw_dfs.items():
    print(f"    {name:10s}  shape={str(df.shape):12s}  "
          f"range={str(df.index.min().date())} to {str(df.index.max().date())}")

# ── STAGE 2 ───────────────────────────────────────────────────────────────────
section("STAGE 2 -- PREPROCESSING")
t = time.time()
all_data, meta = f.stage_2_preprocessing(raw_dfs)
train_idx = meta["train_end_idx"]
train = all_data.iloc[:train_idx]
test  = all_data.iloc[train_idx:]
print(f"  [OK] Completed in {time.time()-t:.2f}s")
print(f"    Combined shape : {all_data.shape}")
print(f"    Train samples  : {len(train)}")
print(f"    Test  samples  : {len(test)}")
print(f"    Columns (first 4): {list(all_data.columns[:4])}")

# ── STAGE 3 ───────────────────────────────────────────────────────────────────
section("STAGE 3 -- BASELINE MODELS (ARIMA / XGBoost / LSTM / Transformer)")
t = time.time()
baseline_results = f.stage_3_baseline_models(train, test)
print(f"  [OK] Completed in {time.time()-t:.2f}s")
ok = sum(
    1 for s in baseline_results.values()
    for m in s.values()
    for h in m.values()
    if "forecast" in h and not np.all(np.isnan(h["forecast"]))
)
print(f"    Series evaluated     : {len(baseline_results)}")
print(f"    Successful forecasts : {ok}")

# ── STAGE 4 ───────────────────────────────────────────────────────────────────
section("STAGE 4 -- CHRONOS T5 ZERO-SHOT FORECASTING")
t = time.time()
chronos_fc, chronos_eval = f.stage_4_chronos_core(train, test)
elapsed4 = time.time() - t
print(f"  [OK] Completed in {elapsed4:.2f}s")

real_fc  = sum(1 for s in chronos_fc.values() for h in s.values()
               if not np.all(np.isnan(h["mean"])))
total_fc = sum(len(s) for s in chronos_fc.values())
print(f"    Series x horizons : {total_fc}  |  Real (non-NaN) forecasts : {real_fc}")

# Show per-horizon forecasts for the Claude trends series
target = next((k for k in chronos_fc if "claude" in k.lower()), None)
if target:
    print(f"\n  Chronos forecasts for '{target}':")
    for hkey in sorted(chronos_fc[target].keys()):
        hdata = chronos_fc[target][hkey]
        mean_v = hdata["mean"]
        p10_v  = hdata["p10"]
        p90_v  = hdata["p90"]
        if np.all(np.isnan(mean_v)):
            print(f"    {hkey:4s}  -> [all NaN]")
        else:
            print(f"    {hkey:4s}  mean = {[round(v,4) for v in mean_v]}")
            print(f"          p10  = {[round(v,4) for v in p10_v]}")
            print(f"          p90  = {[round(v,4) for v in p90_v]}")

# ── STAGE 5 ───────────────────────────────────────────────────────────────────
section("STAGE 5 -- DUAL HYBRID RESIDUAL CORRECTION")
t = time.time()
hybrid = f.stage_5_hybrid_correction(train, chronos_fc)
print(f"  [OK] Completed in {time.time()-t:.2f}s")
print(f"    Branch A (Chronos+ARIMA)   : {len(hybrid.get('branch_a', {}))} series")
print(f"    Branch B (Chronos+XGBoost) : {len(hybrid.get('branch_b', {}))} series")

# ── STAGE 6 ───────────────────────────────────────────────────────────────────
section("STAGE 6 -- THREE-LAYER XAI PIPELINE")
t = time.time()
t_idx  = {col: train.index for col in train.columns}
last   = train.index[-1]
fc_idx = pd.date_range(start=last + pd.DateOffset(months=1), periods=12, freq="MS")
ft_idx = {col: fc_idx for col in train.columns}
xai = f.stage_6_xai_pipeline(
    {"forecasts": chronos_fc, "evaluation": chronos_eval},
    hybrid, t_idx, ft_idx
)
print(f"  [OK] Completed in {time.time()-t:.2f}s")
print(f"    Layer 1 (Attention heatmaps) : done")
print(f"    Layer 2 (Window-SHAP)        : done")
print(f"    Layer 3 (Event attribution)  : done")

# ── STAGE 7 ───────────────────────────────────────────────────────────────────
section("STAGE 7 -- COMPREHENSIVE EVALUATION")
t = time.time()
eval_results = f.stage_7_evaluation(test, train)
print(f"  [OK] Completed in {time.time()-t:.2f}s")

# ── RESULTS TABLE ─────────────────────────────────────────────────────────────
banner("RESULTS -- MAE / RMSE / MAPE / R2  (Claude, Trends series)")

print(f"\n  {'Model':<24} {'Horizon':>8} {'MAE':>10} {'RMSE':>10} {'MAPE%':>10} {'R2':>8}")
print(f"  {'-'*24} {'-'*8} {'-'*10} {'-'*10} {'-'*10} {'-'*8}")

rows = []

# Chronos base metrics
for sname, seval in chronos_eval.items():
    if "claude" not in sname.lower():
        continue
    for hkey, hdata in seval.items():
        m = hdata.get("metrics", {})
        rows.append(("Chronos_Base", hkey,
                      m.get("MAE", np.nan), m.get("RMSE", np.nan),
                      m.get("MAPE", np.nan), m.get("R2", np.nan)))

# Hybrid branch A
for sname, sdata in hybrid.get("branch_a", {}).items():
    if "claude" not in sname.lower():
        continue
    for hkey, hdata in sdata.items():
        m = hdata.get("metrics", {})
        rows.append(("Chronos+ARIMA", hkey,
                      m.get("MAE", np.nan), m.get("RMSE", np.nan),
                      m.get("MAPE", np.nan), m.get("R2", np.nan)))

# Hybrid branch B
for sname, sdata in hybrid.get("branch_b", {}).items():
    if "claude" not in sname.lower():
        continue
    for hkey, hdata in sdata.items():
        m = hdata.get("metrics", {})
        rows.append(("Chronos+XGBoost", hkey,
                      m.get("MAE", np.nan), m.get("RMSE", np.nan),
                      m.get("MAPE", np.nan), m.get("R2", np.nan)))

rows.sort(key=lambda r: (r[1], r[0]))

if rows:
    for model, hkey, mae, rmse, mape, r2 in rows:
        def fmt(v, d=4): return f"{v:.{d}f}" if not np.isnan(v) else "  N/A"
        print(f"  {model:<24} {hkey:>8} {fmt(mae):>10} {fmt(rmse):>10} "
              f"{fmt(mape,2):>10} {fmt(r2,3):>8}")
else:
    # Fallback: show overall performance summary
    perf = eval_results.get("performance_summary", {})
    if perf:
        print(f"\n  Overall performance summary (all series):")
        for model, mae in sorted(perf.items(), key=lambda x: (x[1] or 999)):
            print(f"    {model:<24}  MAE = {mae:.4f}")
    else:
        print("  (detailed metrics saved to results/claude_test/evaluation/)")

# ── FINAL SUMMARY ─────────────────────────────────────────────────────────────
banner("PIPELINE SUMMARY")
total_time = time.time() - total_start
print(f"  Keyword          : Claude")
print(f"  Horizons tested  : 3m, 6m, 12m")
print(f"  Data sources     : Trends + arXiv + GitHub + Funding + Jobs")
print(f"  Total runtime    : {total_time:.1f}s")
print(f"  Results saved to : results/claude_test/")
print()
print(f"  Stage completion:")
print(f"    [1] Data Ingestion          -- DONE")
print(f"    [2] Preprocessing           -- DONE")
print(f"    [3] Baseline Models         -- DONE")
print(f"    [4] Chronos T5 Zero-Shot    -- DONE  ({real_fc}/{total_fc} real forecasts)")
print(f"    [5] Hybrid Correction       -- DONE")
print(f"    [6] XAI Pipeline (3 layers) -- DONE")
print(f"    [7] Evaluation              -- DONE")
print()
print(f"  ALL 7 STAGES COMPLETED SUCCESSFULLY")
print(D1)
