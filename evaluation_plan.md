# Evaluation Plan — Explainable Zero-Shot AI Adoption Forecasting Platform
### Chronos T5-Large + Dual Hybrid Residual Correction + 3-Layer XAI Pipeline
**Version:** 1.0 | **Standard:** NeurIPS-Ready | **Feasibility-Aware**

---

## Table of Contents

1. [Experiment Overview](#1-experiment-overview)
2. [Model Discovery & Classification](#2-model-discovery--classification)
3. [Final Model Selection](#3-final-model-selection)
4. [Dataset & Preprocessing](#4-dataset--preprocessing)
5. [Experiment Design](#5-experiment-design)
6. [Evaluation Metrics](#6-evaluation-metrics)
7. [Execution Plan (Automation-Ready)](#7-execution-plan-automation-ready)
8. [Output Format](#8-output-format)
9. [Visualization Plan](#9-visualization-plan)
10. [XAI Evaluation](#10-xai-evaluation)
11. [Comparative Analysis Template](#11-comparative-analysis-template)
12. [Success Criteria](#12-success-criteria)
13. [Reproducibility Checklist](#13-reproducibility-checklist)
14. [Practical Execution Strategy (Pro Tips)](#14-practical-execution-strategy-pro-tips)

---

## 1. Experiment Overview

### 1.1 Objective

Rigorously evaluate the **Chronos T5-Large + Dual Hybrid Residual Correction** system against a curated set of classical, ML, deep learning, transformer-based, and foundation forecasting models on the task of **AI technology adoption trend forecasting**. The evaluation must:

- Demonstrate that hybrid residual correction improves Chronos zero-shot predictions.
- Establish that the system is competitive with or superior to state-of-the-art alternatives under realistic compute constraints.
- Show that the 3-layer XAI pipeline provides actionable, faithful explanations.
- Produce results suitable for a top-tier venue (NeurIPS / ICML / ICLR).

### 1.2 Research Questions

| ID | Research Question |
|----|-------------------|
| RQ1 | Does dual hybrid residual correction (Chronos+ARIMA, Chronos+XGBoost) significantly improve over raw Chronos zero-shot forecasting? |
| RQ2 | Is Chronos T5-Large + hybrid correction competitive with trained deep learning models (LSTM, N-BEATS, PatchTST) on AI adoption trend data? |
| RQ3 | How does Chronos T5-Large compare against other time-series foundation models (TimesFM, Lag-Llama, Moirai) in a zero-shot setting? |
| RQ4 | Do classical and ML baselines (ARIMA, XGBoost) remain viable when applied as standalone models, and how do they compare when integrated as correctors? |
| RQ5 | How robust is the hybrid system under noise injection, missing data, and structural breaks? |
| RQ6 | Does the 3-layer XAI pipeline produce faithful, human-interpretable explanations consistent with ground-truth events? |
| RQ7 | What is the inference time and memory trade-off between the hybrid system and competing approaches? |

### 1.3 Hypotheses

| Hypothesis | What It Tests |
|------------|---------------|
| **H1**: Chronos+XGBoost hybrid > Chronos zero-shot (MAE ≥ 5% improvement) | Residual correction utility |
| **H2**: Chronos+ARIMA hybrid > standalone ARIMA (captures non-linear trend signals) | Foundation + classical synergy |
| **H3**: Chronos T5-Large zero-shot ≥ TimesFM / Lag-Llama zero-shot on AI trend data | Foundation model comparison |
| **H4**: N-BEATS / PatchTST trained on domain data outperforms zero-shot Chronos | Upper bound reference hypothesis |
| **H5**: Hybrid system outperforms all classical + ML baselines (ARIMA, Prophet, XGBoost standalone) | Practical utility claim |
| **H6**: SHAP attributions in Layer 2 are consistent with known AI trend-driving events | XAI faithfulness |
| **H7**: Hybrid system achieves competitive accuracy at lower inference cost than large foundation alternatives | Efficiency claim |

---

## 2. Model Discovery & Classification

### Feasibility Labels

| Label | Meaning |
|-------|---------|
| ✅ **Local-A** | Runs on single GPU (≤24GB VRAM) or CPU; open-source; practical setup |
| ⚡ **Lightweight-B** | Fast, low compute; ideal for quick benchmarking |
| ⚠️ **Heavy-C** | Multi-GPU or huge compute required; impractical to fully reproduce locally |
| 🌐 **API-D** | Closed/proprietary; API-access only or cite published benchmark results |

---

### 2.1 Classical Models

#### ARIMA / SARIMA
- **Description**: AutoRegressive Integrated Moving Average; SARIMA extends it with seasonal differencing. The workhorse of statistical forecasting.
- **Key Parameters**: `(p, d, q)` and `(P, D, Q, s)` for seasonal variant; auto-selected via `pmdarima.auto_arima`.
- **Training**: Fitted per-series on training split; no GPU required.
- **Feasibility**: ⚡ **Lightweight-B** — Already implemented in `src/models/baselines.py` via `pmdarima`.
- **Why Included**: Provides the classical linear baseline. In the hybrid branch, ARIMA models Chronos residuals (Branch A). Essential to test whether standalone ARIMA remains competitive vs. the hybrid.
- **Hypothesis Tested**: H2, H5.

#### ETS (Exponential Smoothing State Space)
- **Description**: Error-Trend-Seasonality decomposition model; captures trend and seasonality adaptively. Available via `statsmodels.tsa.exponential_smoothing`.
- **Key Parameters**: `trend`, `seasonal`, `damped_trend`; auto-selected by AIC.
- **Training**: Fast closed-form fitting per series.
- **Feasibility**: ⚡ **Lightweight-B** — Simple to add alongside ARIMA.
- **Why Included**: Represents a stronger classical alternative to ARIMA; often outperforms on shorter series. Provides a second classical anchor point.
- **Hypothesis Tested**: H5.

#### Prophet
- **Description**: Facebook's additive decomposition model with automatic changepoint detection; handles holidays and missing data natively.
- **Key Parameters**: `changepoint_prior_scale`, `seasonality_mode`; already in `requirements.txt`.
- **Training**: Bayesian optimization per series (~seconds on CPU).
- **Feasibility**: ✅ **Local-A** — Already implemented in `src/models/baselines.py`.
- **Why Included**: Explicitly designed for trend data with structural breaks (e.g., viral AI events like ChatGPT launch). Critical classical comparator for AI adoption trends.
- **Hypothesis Tested**: H5. Changepoint detection makes it a natural competitor for event-driven trend data.

---

### 2.2 Machine Learning Models

#### XGBoost (Standalone)
- **Description**: Gradient-boosted decision trees with lag features, rolling statistics, and temporal encodings as input. Treated as a supervised regression problem.
- **Key Parameters**: `n_estimators=500`, `max_depth=6`, `learning_rate=0.05`; feature set: lags 1–12, rolling mean/std, month/year encodings.
- **Training**: Tabular feature matrix; CPU-based; ≤30 seconds per series.
- **Feasibility**: ⚡ **Lightweight-B** — Already implemented.
- **Why Included**: In hybrid Branch B, XGBoost corrects Chronos residuals. Standalone XGBoost serves as the ablation baseline — can it achieve similar performance without Chronos?
- **Hypothesis Tested**: H1, H4 (upper bound for ML-only approach).

#### LightGBM
- **Description**: Gradient boosting with leaf-wise growth; typically faster and more memory-efficient than XGBoost on tabular time-series.
- **Key Parameters**: `num_leaves=63`, `learning_rate=0.05`, `n_estimators=500`; same lag-feature engineering as XGBoost.
- **Training**: CPU; faster than XGBoost; `pip install lightgbm`.
- **Feasibility**: ⚡ **Lightweight-B** — Easy to add as a complementary ML model.
- **Why Included**: Stronger ML baseline than XGBoost in many settings; tests whether the residual correction benefit is specific to XGBoost or generalizes. Adds credibility to the ML section of the paper.
- **Hypothesis Tested**: H5.

---

### 2.3 Deep Learning Models

#### LSTM (Long Short-Term Memory)
- **Description**: Recurrent neural network with gating mechanisms; the standard deep learning baseline for time series.
- **Key Parameters**: 2 layers, hidden size 128, dropout 0.2, window size 24; trained with Adam optimizer.
- **Training**: ~5–15 minutes per series on GPU; CPU feasible for short series.
- **Feasibility**: ✅ **Local-A** — Already in `requirements.txt` via `torch`; implemented in `src/models/baselines.py`.
- **Why Included**: Canonical deep learning baseline. Expected to perform well with sufficient training data; establishes the "trained model" performance floor for DL methods.
- **Hypothesis Tested**: H2, H4.

#### N-BEATS (Neural Basis Expansion Analysis for Interpretable Time Series)
- **Description**: Stack of fully connected residual blocks with backward/forward projections; achieves strong M4 competition results with no exogenous features.
- **Key Parameters**: `stack_types=['trend', 'seasonality']`, `num_blocks=3`, `layer_size=512`, `horizon=H`, `backcast_size=5*H`.
- **Training**: ~20–40 min per series on GPU; install via `neuralforecast` (`pip install neuralforecast`).
- **Feasibility**: ✅ **Local-A** — Single GPU; open-source via Nixtla's `neuralforecast` library.
- **Why Included**: State-of-the-art trained model for univariate time series; strong academic credibility (Oreshkin et al., 2020). Tests H4: does a trained SOTA model beat zero-shot Chronos?
- **Hypothesis Tested**: H2, H4.

#### N-HiTS (Neural Hierarchical Interpolation for Time Series)
- **Description**: Extends N-BEATS with multi-rate sampling and hierarchical interpolation; designed for long-horizon forecasting.
- **Key Parameters**: `stacks=3`, `layers=2`, `layer_size=512`; multi-scale pooling kernels `[2, 4, 8]`.
- **Training**: ~30–60 min per series on GPU; same library as N-BEATS (`neuralforecast`).
- **Feasibility**: ✅ **Local-A** — Same setup as N-BEATS; marginal additional cost.
- **Why Included**: Stronger than N-BEATS on longer horizons (6–12 months). Directly relevant to the forecasting horizons in this system.
- **Hypothesis Tested**: H2, H4.

#### TCN (Temporal Convolutional Network)
- **Description**: 1D dilated causal convolutions with residual connections; parallelizable unlike RNNs.
- **Key Parameters**: `num_channels=[32,64,128]`, `kernel_size=3`, `dropout=0.2`, dilation factor 2.
- **Training**: Faster than LSTM; ~10 min per series on GPU; available via `torch`.
- **Feasibility**: ✅ **Local-A** — Pure PyTorch; no additional packages required.
- **Why Included**: Represents a computationally efficient DL alternative to LSTM; valuable efficiency-accuracy trade-off data point for the paper.
- **Hypothesis Tested**: H2, H7 (efficiency comparison).

---

### 2.4 Transformer-Based Models

#### PatchTST
- **Description**: Patches time series into sub-sequences as tokens; uses standard Transformer with channel independence. State-of-the-art for long-sequence time-series forecasting (Nie et al., 2022).
- **Key Parameters**: `patch_len=16`, `stride=8`, `d_model=128`, `n_heads=8`, `e_layers=3`, `dropout=0.1`.
- **Training**: ~45–90 min on GPU; available via `neuralforecast` or the original PyTorch implementation.
- **Feasibility**: ✅ **Local-A** — Single 24GB GPU handles this comfortably for moderate series length.
- **Why Included**: Current SOTA transformer for univariate time series; critical for demonstrating that zero-shot Chronos + hybrid can be competitive without task-specific training. High publication credibility.
- **Hypothesis Tested**: H2, H3, H4.

#### Autoformer
- **Description**: Introduces auto-correlation mechanism and series decomposition for long-range forecasting. Published at NeurIPS 2021.
- **Key Parameters**: `d_model=512`, `n_heads=8`, `e_layers=2`, moving average kernel 25.
- **Training**: ~60–90 min on GPU; available via `neuralforecast`.
- **Feasibility**: ✅ **Local-A** — Manageable on single GPU; lower priority than PatchTST.
- **Why Included**: Represents decomposition-based Transformer family. Included as optional extended comparison to strengthen transformer section of the paper.
- **Hypothesis Tested**: H2, H4.
- **Priority**: Extended (optional).

#### Informer
- **Description**: ProbSparse attention for long-sequence efficiency; AAAI 2021 Best Paper. Now considered a weaker baseline vs. PatchTST.
- **Feasibility**: ✅ **Local-A** — Available via `neuralforecast`.
- **Why Included**: Historical landmark — include if journal-length paper; skip for workshop/conference with tight page limits.
- **Priority**: Reference only (cite benchmark results from published literature if needed).

---

### 2.5 Foundation / Pre-trained Time Series Models

#### Chronos T5-Small and Chronos T5-Base (Amazon)
- **Description**: Smaller variants of the same Chronos family as the proposed system's core. Used to ablate the effect of model capacity.
- **Key Parameters**: Zero-shot inference only; `amazon/chronos-t5-small` (~8M params), `amazon/chronos-t5-base` (~200M params).
- **Training**: No fine-tuning; zero-shot via HuggingFace.
- **Feasibility**: ✅ **Local-A** — Already in `requirements.txt` via `chronos-forecasting`.
- **Why Included**: Essential capacity ablation — does T5-Large (710M params) bring meaningful gains over smaller Chronos variants for AI trend data? Direct comparison within the same model family.
- **Hypothesis Tested**: H1, H3.

#### TimesFM (Google DeepMind)
- **Description**: 200M parameter decoder-only foundation model for time series; pre-trained on a large corpus of real-world time series. Released as open-source in 2024.
- **Key Parameters**: Context length up to 512; zero-shot; `pip install timesfm`.
- **Training**: Zero-shot inference; ~4GB VRAM.
- **Feasibility**: ✅ **Local-A** — Open-source; runs on single GPU; install from `google-research/timesfm` GitHub.
- **Why Included**: The most credible Google competitor to Chronos; published and increasingly cited. Direct zero-shot comparison is a key contribution of the foundation model section.
- **Hypothesis Tested**: H3.

#### Lag-Llama
- **Description**: Probabilistic foundation model based on LLaMA architecture; pre-trained on a corpus of diverse time series.
- **Key Parameters**: Context length 32; probabilistic outputs; ~3GB VRAM; `pip install lag-llama`.
- **Training**: Zero-shot; available from HuggingFace (`time-series-foundation-models/Lag-Llama`).
- **Feasibility**: ✅ **Local-A** — Lightweight enough for single GPU; occasional setup friction with dependencies.
- **Why Included**: Represents LLM-architecture-based TS foundation models; important to compare against for completeness of foundation model section.
- **Hypothesis Tested**: H3.

#### Moirai (Salesforce)
- **Description**: Universal forecasting model from Salesforce Research; pre-trained on LOTSA dataset (27B observations); supports multivariate and univariate settings.
- **Key Parameters**: Context length up to 5000; available in Small/Base/Large; `pip install uni2ts`.
- **Training**: Zero-shot; HuggingFace model hub.
- **Feasibility**: ✅ **Local-A** (Small/Base) / ⚠️ **Heavy-C** (Large on CPU) — Use Moirai-Base (~100M params) for local comparison.
- **Why Included**: Strong Salesforce-backed competitor; Moirai-Base is becoming a standard foundation model benchmark in recent TS papers. Inclusion significantly strengthens foundation model comparison.
- **Hypothesis Tested**: H3.

#### TimeGPT (Nixtla)
- **Description**: Proprietary closed-source foundation model; API-only access; strong performance on benchmark datasets.
- **Key Parameters**: API call; `pip install nixtla`; requires API key from Nixtla.
- **Training**: API inference only; cannot be trained or modified.
- **Feasibility**: 🌐 **API-D** — Free tier available with limited calls; suitable for targeted comparison on key series/horizons.
- **Why Included**: Commonly cited in practitioner literature; inclusion adds a "commercial API" reference point. Use sparingly (50–100 API calls for selected keywords/horizons only) or cite published Nixtla benchmark results if API quota is insufficient.
- **Hypothesis Tested**: H3 (reference baseline).

---

## 3. Final Model Selection

### 3.1 Core Models — MUST RUN

| # | Model | Category | Feasibility | Role |
|---|-------|----------|-------------|------|
| 1 | **ARIMA** (auto) | Classical | ⚡ B | Classical anchor; Branch A corrector |
| 2 | **Prophet** | Classical | ✅ A | Trend-aware classical; changepoint detection |
| 3 | **ETS** | Classical | ⚡ B | Second classical anchor |
| 4 | **XGBoost (standalone)** | ML | ⚡ B | ML baseline; Branch B corrector ablation |
| 5 | **LightGBM** | ML | ⚡ B | Stronger ML baseline |
| 6 | **LSTM** | Deep Learning | ✅ A | DL baseline; trained model reference |
| 7 | **N-BEATS** | Deep Learning | ✅ A | SOTA trained model; academic credibility |
| 8 | **PatchTST** | Transformer | ✅ A | Current SOTA transformer; high-impact comparison |
| 9 | **Chronos T5-Small** | Foundation | ✅ A | Capacity ablation within Chronos family |
| 10 | **Chronos T5-Base** | Foundation | ✅ A | Capacity ablation within Chronos family |
| 11 | **Chronos T5-Large (zero-shot)** | Foundation | ✅ A | Core model — raw, before hybrid correction |
| 12 | **Chronos+ARIMA (Branch A)** | Hybrid | ✅ A | Proposed model — Branch A |
| 13 | **Chronos+XGBoost (Branch B)** | Hybrid | ✅ A | Proposed model — Branch B |

**Total core: 13 configurations (11 independent models + 2 hybrid variants)**

### 3.2 Extended Models — OPTIONAL (if compute/time allows)

| # | Model | Feasibility | Notes |
|---|-------|-------------|-------|
| 14 | **N-HiTS** | ✅ A | Long-horizon complement to N-BEATS; same library |
| 15 | **TCN** | ✅ A | Efficient DL; adds efficiency data point |
| 16 | **TimesFM** | ✅ A | Google foundation model; strong RQ3 evidence |
| 17 | **Lag-Llama** | ✅ A | LLM-based foundation; broadens foundation section |
| 18 | **Moirai-Base** | ✅ A | Salesforce foundation model; high citation potential |
| 19 | **Autoformer** | ✅ A | Decomposition Transformer; transformer section depth |

### 3.3 Reference Models — API / LITERATURE ONLY

| # | Model | Feasibility | Strategy |
|---|-------|-------------|----------|
| 20 | **TimeGPT** | 🌐 D | Use 50–100 API calls on 2–3 representative keywords; mark as "reference" in tables |
| 21 | **FEDformer / Informer** | ✅ A | Cite existing benchmark results from published TS papers; skip local re-implementation |

---

## 4. Dataset & Preprocessing

### 4.1 Data Sources (from `src/data/ingestion.py`)

| Source | Signal | Format |
|--------|--------|--------|
| Google Trends (`pytrends`) | Search interest (0–100 normalized) for keywords: "ChatGPT", "LLM", "Generative AI", "AI adoption", etc. | Monthly, 2004–present |
| arXiv API | Monthly paper counts per AI topic | Monthly counts |
| GitHub API | Repository creation/star counts for AI repos | Monthly counts |
| Funding data | AI investment amounts (optional enrichment) | Monthly/quarterly |
| Job postings | AI-related job listing counts (optional enrichment) | Monthly counts |

### 4.2 Primary Series for Evaluation

Prioritize Google Trends series due to their clean, normalized structure and public reproducibility:

- **Tier 1 (required)**: ChatGPT, LLM, Generative AI, Machine Learning, Deep Learning — 5 series.
- **Tier 2 (recommended)**: GPT-4, AI chip, Stable Diffusion, Transformer model — 4 additional series.
- **Combined**: 9 series × 3 horizons × 13 models = ~350 experimental configurations.

### 4.3 Train / Test Split

```
Total data range: January 2004 – Present (~240+ monthly observations)
Training window:  Jan 2004 – Dec 2022  (use 80% for training; validation: last 12 months of train)
Test window:      Jan 2023 – Jun 2024  (18 months of held-out data)
Forecast horizons: H = {3, 6, 12} months
```

**Important**: Zero-shot models (Chronos, TimesFM, Lag-Llama, Moirai) receive only the training window as context at inference time. They never see test data.

### 4.4 Preprocessing Pipeline (from `src/data/preprocessing.py`)

All models receive identically preprocessed data:

1. **Missing value imputation**: Linear interpolation for gaps ≤ 3 months; forward fill otherwise.
2. **Outlier detection**: IQR-based capping (1.5× IQR); log transformation for heavy-tailed series.
3. **Stationarity test**: ADF test; differencing applied if non-stationary (d=1 or d=2).
4. **Normalization**: Min-max scaling to [0,1] for DL/Transformer models; original scale preserved for ARIMA/ETS/Prophet.
5. **Feature engineering** (for XGBoost/LightGBM): Lag features (1,2,3,6,12), rolling mean/std (3,6,12), month and year encodings, trend index.
6. **Seasonality handling**: Monthly seasonal dummies where applicable.

**Fair Comparison Rule**: Every model uses the exact same processed series. Scaling/inverse-scaling is applied consistently before metric computation.

### 4.5 Cross-Validation Strategy

For trained models, use **expanding window time-series cross-validation**:
- 3 folds; minimum training size 48 months.
- For DL models, use the best-checkpoint model (lowest validation RMSE) for final test evaluation.
- Zero-shot models: no cross-validation (inference only); direct evaluation on test split.

---

## 5. Experiment Design

### 5.1 Core Benchmark — Full Grid

**All 13 core models × 9 series × 3 horizons = 351 evaluation runs**

```python
for model in CORE_MODELS:           # 13 configurations
    for series in KEYWORD_SERIES:   # 9 series
        for horizon in [3, 6, 12]:  # 3 horizons
            forecast = model.predict(context, horizon)
            metrics = evaluate(forecast, test[series][:horizon])
            log_results(model, series, horizon, metrics)
```

This produces a comprehensive metrics table covering every combination.

### 5.2 Advanced Comparison Experiments

#### 5.2.1 Foundation Model Head-to-Head (RQ3 / H3)

Compare ALL available foundation models in pure zero-shot mode on the same test splits:

| Configuration | Models | Metric Focus |
|--------------|--------|--------------|
| Zero-shot only | Chronos-Small, -Base, -Large, TimesFM, Lag-Llama, Moirai-Base, TimeGPT* | MAE, RMSE, WQL (Weighted Quantile Loss) |

Goal: Establish whether Chronos T5-Large is the best available zero-shot foundation model for AI trend data, or whether alternatives dominate.

#### 5.2.2 Hybrid vs. Non-Hybrid Comparison (RQ1 / H1, H2)

| Group | Models |
|-------|--------|
| Non-hybrid (zero-shot) | Chronos T5-Large raw |
| Non-hybrid (trained) | ARIMA, XGBoost, N-BEATS, PatchTST |
| Hybrid (proposed) | Chronos+ARIMA, Chronos+XGBoost |

Demonstrate: Δ(hybrid − raw Chronos) > 0 with statistical significance.

#### 5.2.3 Zero-Shot vs. Trained Model Comparison (RQ2)

| Group | Training Cost | Performance |
|-------|--------------|-------------|
| Zero-shot | ~seconds (inference only) | ? |
| Trained: Classical | Minutes (per series) | ? |
| Trained: ML | Minutes (per series) | ? |
| Trained: DL/Transformer | Hours (per series/dataset) | ? |

This produces the **compute–accuracy Pareto frontier** — a highly publishable result.

#### 5.2.4 Chronos Capacity Ablation

Compare within Chronos family:

```
Chronos-Small (0-shot) → Chronos-Base (0-shot) → Chronos-Large (0-shot)
                                                         ↓
                                              + ARIMA correction (Branch A)
                                              + XGBoost correction (Branch B)
```

Expected finding: T5-Large > Base > Small; hybrid further improves all.

### 5.3 Ablation Studies

| Ablation | What is Removed | Hypothesis |
|----------|----------------|------------|
| **Abl-1**: No hybrid correction | Remove residual correction; use raw Chronos only | Quantifies hybrid contribution |
| **Abl-2**: ARIMA branch only | Disable XGBoost branch | Quantifies Branch B contribution |
| **Abl-3**: XGBoost branch only | Disable ARIMA branch | Quantifies Branch A contribution |
| **Abl-4**: No preprocessing | Skip imputation, outlier removal, differencing | Quantifies preprocessing contribution |
| **Abl-5**: No smoothing | Skip rolling smoothing in preprocessing | Fine-grained preprocessing ablation |
| **Abl-6**: No XAI pipeline | Disable explainability computation | Cost-benefit of XAI overhead |
| **Abl-7**: Reduced context window | Chronos context = 12 months vs. full history | Sensitivity to context length |
| **Abl-8**: Feature ablation (XGBoost) | Remove lag features; remove rolling features | Feature importance for Branch B |

Report ablation results as a delta table: Δ MAE vs. full system.

### 5.4 Robustness / Stress Testing

#### 5.4.1 Noise Injection

```python
# Add Gaussian noise at increasing SNR levels
for noise_level in [0.01, 0.05, 0.10, 0.20]:  # σ as fraction of series range
    noisy_series = series + np.random.normal(0, noise_level * series.std(), len(series))
    evaluate_all_models(noisy_series)
```

Report: MAE degradation rate per model as noise increases. Models with lower degradation rate are more robust.

#### 5.4.2 Missing Data Simulation

```python
for missing_pct in [0.05, 0.10, 0.20, 0.30]:  # % of observations randomly removed
    masked_series = introduce_missingness(series, missing_pct)
    evaluate_all_models(masked_series)  # after standard imputation
```

Report: RMSE vs. completeness curve.

#### 5.4.3 Structural Break Simulation

AI adoption trends inherently contain structural breaks (e.g., ChatGPT launch, GPT-4 release). Simulate synthetic breaks:

```python
# Insert a sudden level shift at 6 months before test period end
break_series = series.copy()
break_series[-6:] = break_series[-6:] * 2.5  # simulate viral adoption event
evaluate_all_models(break_series)
```

Expected finding: Prophet (changepoints) and Chronos (pre-trained on diverse trends) should be most robust.

#### 5.4.4 Short History Simulation

```python
# Simulate cold-start: only 12, 24, 36 months of training data
for history_len in [12, 24, 36, 60, 120]:
    short_series = series[-history_len:]
    evaluate_zero_shot_vs_trained(short_series)
```

Expected finding: Zero-shot Chronos/foundation models outperform trained models with short history — a strong argument for the proposed system.

### 5.5 Scalability & Efficiency Benchmarks

Measure for each model:

| Metric | Measurement Method |
|--------|--------------------|
| **Training time** | `time.perf_counter()` wall clock; GPU-hours for DL |
| **Inference time** | Single-series prediction time (ms); batch of 9 series |
| **Memory (RAM)** | `psutil.Process().memory_info().rss` before/after |
| **GPU VRAM** | `torch.cuda.max_memory_allocated()` |
| **Model size (disk)** | Serialized checkpoint size (MB) |

Report as a separate efficiency table alongside accuracy metrics.

```python
import time, psutil, torch

def benchmark_model(model, context, horizon, n_runs=10):
    times = []
    for _ in range(n_runs):
        start = time.perf_counter()
        _ = model.predict(context, horizon)
        times.append(time.perf_counter() - start)
    return {
        'mean_ms': np.mean(times) * 1000,
        'std_ms': np.std(times) * 1000,
        'memory_mb': psutil.Process().memory_info().rss / 1e6,
        'vram_mb': torch.cuda.max_memory_allocated() / 1e6 if torch.cuda.is_available() else 0
    }
```

---

## 6. Evaluation Metrics

### 6.1 Point Forecast Accuracy

| Metric | Formula | Notes |
|--------|---------|-------|
| **MAE** | `mean(|y - ŷ|)` | Primary metric; scale-dependent |
| **RMSE** | `sqrt(mean((y - ŷ)²))` | Penalizes large errors |
| **MAPE** | `mean(|y - ŷ| / |y|) × 100` | Percentage; undefined when y=0; use sMAPE as fallback |
| **sMAPE** | `mean(2|y-ŷ|/(|y|+|ŷ|)) × 100` | Symmetric; handles near-zero values |
| **R²** | `1 - SS_res/SS_tot` | Explained variance; can be negative |
| **MASE** | `MAE / MAE_naive` | Scale-free; recommended for M-competition style reporting |

**Primary reporting metric: MAE and RMSE** (most interpretable for practitioners).

### 6.2 Probabilistic / Interval Metrics

For models that produce prediction intervals (Chronos, Lag-Llama, Moirai):

| Metric | Notes |
|--------|-------|
| **Coverage (90% CI)** | % of true values within predicted 90% interval; target ≈ 0.90 |
| **Interval Width** | Mean width of 90% CI; narrower is better if coverage maintained |
| **WQL** | Weighted Quantile Loss; primary metric for probabilistic forecasting |
| **CRPS** | Continuous Ranked Probability Score; proper scoring rule |

### 6.3 Statistical Significance Tests

#### Diebold-Mariano (DM) Test

Test whether two forecasts have statistically different accuracy:

```python
from scipy.stats import t
from arch.unitroot import ADF

def diebold_mariano_test(e1, e2, h=1, loss='squared'):
    """
    e1, e2: forecast error sequences for two competing models
    h: forecast horizon (1 for one-step, H for H-step)
    """
    if loss == 'squared':
        d = e1**2 - e2**2
    elif loss == 'absolute':
        d = np.abs(e1) - np.abs(e2)
    
    d_bar = np.mean(d)
    gamma_0 = np.var(d, ddof=1)
    
    # Newey-West HAC variance for h-step ahead
    T = len(d)
    sigma2_d = gamma_0
    for k in range(1, h):
        gamma_k = np.cov(d[k:], d[:-k])[0, 1]
        sigma2_d += 2 * (1 - k/h) * gamma_k
    
    dm_stat = d_bar / np.sqrt(sigma2_d / T)
    p_value = 2 * t.sf(np.abs(dm_stat), df=T-1)
    return dm_stat, p_value
```

Apply: Proposed hybrid vs. each competitor model. Report DM statistic and p-value in results table.

#### Model Confidence Set (MCS)

Use the Model Confidence Set (Hansen et al., 2011) to identify the set of models that cannot be statistically distinguished from the best performer:

```python
# pip install arch
from arch.bootstrap import MCS
mcs = MCS(losses_matrix, size=0.10)  # losses: T × n_models matrix
mcs.compute()
```

#### Wilcoxon Signed-Rank Test

For paired non-parametric comparison across series:

```python
from scipy.stats import wilcoxon
stat, p = wilcoxon(errors_model1, errors_model2)
```

### 6.4 Efficiency Metrics

| Metric | Unit |
|--------|------|
| Training time | seconds / hours |
| Inference time (single series) | milliseconds |
| Inference time (batch, 9 series) | seconds |
| Peak RAM usage | MB |
| Peak GPU VRAM | MB |
| Model size (disk) | MB |

---

## 7. Execution Plan (Automation-Ready)

### 7.1 Directory Structure

```
evaluation/
  configs/
    model_config.yaml          # Model hyperparameters
    dataset_config.yaml        # Series, horizons, split dates
    experiment_config.yaml     # Which experiments to run
  runners/
    run_core_benchmark.py      # Main evaluation loop
    run_ablations.py           # Ablation experiments
    run_robustness.py          # Stress tests
    run_efficiency.py          # Timing / memory benchmarks
    run_foundation_compare.py  # Foundation model head-to-head
  results/
    raw/                       # Per-run JSON outputs
    aggregated/                # Aggregated CSV tables
    figures/                   # Generated plots
  utils/
    metrics.py                 # All metric computations
    statistical_tests.py       # DM, MCS, Wilcoxon
    logging_utils.py           # Structured logging
    model_registry.py          # Model factory and instantiation
```

### 7.2 Core Benchmark Runner

```python
# evaluation/runners/run_core_benchmark.py
import json, time, logging
from pathlib import Path
from itertools import product

from utils.model_registry import get_model
from utils.metrics import compute_all_metrics
from utils.logging_utils import setup_logger

MODELS = [
    'arima', 'ets', 'prophet',
    'xgboost', 'lightgbm',
    'lstm', 'nbeats', 'patchtst',
    'chronos-small', 'chronos-base', 'chronos-large',
    'chronos-arima-hybrid', 'chronos-xgboost-hybrid'
]
SERIES = ['chatgpt', 'llm', 'generative_ai', 'machine_learning',
          'deep_learning', 'gpt4', 'ai_chip', 'stable_diffusion', 'transformer_model']
HORIZONS = [3, 6, 12]

logger = setup_logger('core_benchmark')
results_dir = Path('evaluation/results/raw')
results_dir.mkdir(parents=True, exist_ok=True)

all_results = []

for model_name, series_name, horizon in product(MODELS, SERIES, HORIZONS):
    run_id = f"{model_name}__{series_name}__H{horizon}"
    logger.info(f"Running: {run_id}")
    
    try:
        # Load data
        train, test = load_split(series_name, horizon)
        
        # Instantiate and fit model
        model = get_model(model_name, horizon=horizon)
        t0 = time.perf_counter()
        model.fit(train)
        train_time = time.perf_counter() - t0
        
        # Inference
        t0 = time.perf_counter()
        forecast = model.predict(train, horizon)
        infer_time = time.perf_counter() - t0
        
        # Metrics
        metrics = compute_all_metrics(
            y_true=test[:horizon],
            y_pred=forecast,
            train=train
        )
        
        record = {
            'run_id': run_id,
            'model': model_name,
            'series': series_name,
            'horizon': horizon,
            'train_time_s': train_time,
            'infer_time_ms': infer_time * 1000,
            **metrics,
            'timestamp': time.strftime('%Y-%m-%dT%H:%M:%S')
        }
        
        # Persist forecast arrays
        np.save(results_dir / f"{run_id}_forecast.npy", forecast)
        np.save(results_dir / f"{run_id}_actual.npy", test[:horizon].values)
        
        all_results.append(record)
        logger.info(f"  MAE={metrics['mae']:.4f} | RMSE={metrics['rmse']:.4f} | "
                    f"Train={train_time:.1f}s | Infer={infer_time*1000:.1f}ms")
        
    except Exception as e:
        logger.error(f"FAILED: {run_id} — {str(e)}")
        all_results.append({'run_id': run_id, 'status': 'failed', 'error': str(e)})

# Save aggregated results
import pandas as pd
df = pd.DataFrame(all_results)
df.to_csv('evaluation/results/aggregated/core_benchmark.csv', index=False)
logger.info(f"Core benchmark complete. {len(df)} runs saved.")
```

### 7.3 Model Registry (Factory Pattern)

```python
# evaluation/utils/model_registry.py

def get_model(name: str, horizon: int, **kwargs):
    if name == 'arima':
        from models.baselines import ARIMAWrapper
        return ARIMAWrapper()
    elif name == 'ets':
        from statsmodels.tsa.exponential_smoothing.ets import ETSModel
        return ETSWrapper()
    elif name == 'prophet':
        from models.baselines import ProphetWrapper
        return ProphetWrapper()
    elif name == 'xgboost':
        from models.baselines import XGBoostWrapper
        return XGBoostWrapper(horizon=horizon)
    elif name == 'lightgbm':
        return LightGBMWrapper(horizon=horizon)
    elif name == 'lstm':
        from models.baselines import LSTMWrapper
        return LSTMWrapper(horizon=horizon)
    elif name == 'nbeats':
        from neuralforecast import NeuralForecast
        from neuralforecast.models import NBEATS
        return NBEATSWrapper(horizon=horizon)
    elif name == 'patchtst':
        from neuralforecast.models import PatchTST
        return PatchTSTWrapper(horizon=horizon)
    elif name.startswith('chronos'):
        from models.chronos_model import ChronosWrapper
        size = name.split('-')[1] if '-' in name else 'large'
        return ChronosWrapper(size=size)
    elif name == 'chronos-arima-hybrid':
        from hybrid.residual_correction import ChronosARIMAHybrid
        return ChronosARIMAHybrid()
    elif name == 'chronos-xgboost-hybrid':
        from hybrid.residual_correction import ChronosXGBoostHybrid
        return ChronosXGBoostHybrid()
    else:
        raise ValueError(f"Unknown model: {name}")
```

### 7.4 Metrics Utility

```python
# evaluation/utils/metrics.py
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

def compute_all_metrics(y_true, y_pred, train=None):
    y_true = np.array(y_true)
    y_pred = np.array(y_pred)
    
    mae = mean_absolute_error(y_true, y_pred)
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    
    # sMAPE (safe against zero)
    smape = np.mean(2 * np.abs(y_true - y_pred) / (np.abs(y_true) + np.abs(y_pred) + 1e-8)) * 100
    
    # MAPE (skip zeros)
    mask = y_true != 0
    mape = np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100 if mask.any() else np.nan
    
    r2 = r2_score(y_true, y_pred)
    
    # MASE
    if train is not None:
        naive_errors = np.abs(np.diff(np.array(train)))
        mase_denom = naive_errors.mean() if len(naive_errors) > 0 else 1.0
        mase = mae / mase_denom
    else:
        mase = np.nan
    
    return {
        'mae': mae, 'rmse': rmse, 'smape': smape,
        'mape': mape, 'r2': r2, 'mase': mase
    }
```

### 7.5 Logging Format (Structured JSON)

```python
# Every run emits:
{
  "run_id": "chronos-large__chatgpt__H6",
  "model": "chronos-large",
  "series": "chatgpt",
  "horizon": 6,
  "mae": 3.214,
  "rmse": 4.891,
  "smape": 12.34,
  "mape": 11.89,
  "r2": 0.821,
  "mase": 0.734,
  "train_time_s": 0.0,
  "infer_time_ms": 847.2,
  "peak_ram_mb": 2314.5,
  "peak_vram_mb": 3891.2,
  "timestamp": "2024-06-01T14:22:33",
  "status": "success"
}
```

---

## 8. Output Format

### 8.1 Primary Results Table (per horizon)

For H=6 (replicate for H=3, H=12):

| Model | Category | MAE↓ | RMSE↓ | sMAPE↓ | R²↑ | MASE↓ | DM vs Hybrid | p-value |
|-------|----------|------|-------|--------|-----|-------|--------------|---------|
| ARIMA | Classical | – | – | – | – | – | – | – |
| ETS | Classical | – | – | – | – | – | – | – |
| Prophet | Classical | – | – | – | – | – | – | – |
| XGBoost | ML | – | – | – | – | – | – | – |
| LightGBM | ML | – | – | – | – | – | – | – |
| LSTM | Deep Learning | – | – | – | – | – | – | – |
| N-BEATS | Deep Learning | – | – | – | – | – | – | – |
| PatchTST | Transformer | – | – | – | – | – | – | – |
| Chronos-Small | Foundation | – | – | – | – | – | – | – |
| Chronos-Base | Foundation | – | – | – | – | – | – | – |
| Chronos-Large | Foundation | – | – | – | – | – | – | – |
| **Chronos+ARIMA** | **Hybrid** | **–** | **–** | **–** | **–** | **–** | **—** | **—** |
| **Chronos+XGBoost** | **Hybrid** | **–** | **–** | **–** | **–** | **–** | **—** | **—** |

Bold = proposed model. Best value per column underlined.

### 8.2 Efficiency Table

| Model | Train Time | Infer Time (ms) | Peak RAM (MB) | VRAM (MB) | Model Size (MB) |
|-------|-----------|----------------|---------------|-----------|-----------------|
| ARIMA | ~5s | 12 | 180 | 0 | <1 |
| ... | ... | ... | ... | ... | ... |

### 8.3 Ablation Results Table

| Configuration | MAE | ΔMAE vs Full | Verdict |
|--------------|-----|-------------|---------|
| Full system (Chronos+XGBoost) | – | 0.000 | Baseline |
| No hybrid correction | – | +X.XXX | Hybrid needed |
| ARIMA branch only | – | +X.XXX | XGB branch needed |
| No preprocessing | – | +X.XXX | Preprocessing matters |
| ... | ... | ... | ... |

### 8.4 Robustness Results Table

| Model | Clean MAE | Noise 5% | Noise 10% | Missing 10% | Missing 20% | Break Δ |
|-------|-----------|----------|-----------|-------------|-------------|---------|
| ... | ... | ... | ... | ... | ... | ... |

### 8.5 Prediction Storage

```
results/
  core_benchmark/
    {model}__{series}__H{horizon}_forecast.npy    # shape: (horizon,)
    {model}__{series}__H{horizon}_actual.npy      # shape: (horizon,)
    {model}__{series}__H{horizon}_lower90.npy     # probabilistic models only
    {model}__{series}__H{horizon}_upper90.npy     # probabilistic models only
  aggregated/
    core_benchmark.csv
    ablations.csv
    robustness.csv
    efficiency.csv
    statistical_tests.csv
```

---

## 9. Visualization Plan

### 9.1 Forecast Overlay Plots

For each keyword × horizon combination, generate a 4-panel forecast comparison:

```python
# Panel 1: Classical models (ARIMA, ETS, Prophet)
# Panel 2: ML models (XGBoost, LightGBM)
# Panel 3: DL/Transformer (LSTM, N-BEATS, PatchTST)
# Panel 4: Foundation models + Hybrids (Chronos-Large, Chronos+XGB, Chronos+ARIMA)
# Each panel: historical series (black), test actuals (dashed), model forecasts (colored)
# Add 90% prediction intervals where available
```

Produce 9 keywords × 3 horizons = 27 multi-panel figures.

### 9.2 Model Comparison Charts

- **Heatmap**: Model × Keyword MAE matrix (models as rows, keywords as columns); color = normalized MAE; immediately shows which model wins per domain.
- **Bar chart (per horizon)**: Mean MAE across all keywords, with 95% CI error bars; sort ascending.
- **Radar chart**: 6-axis comparison (MAE, RMSE, sMAPE, R², inference speed, memory) for top-5 models.
- **Rank plot**: Model rankings across all series and horizons (lower rank = better); similar to M-competition reporting.

### 9.3 Efficiency-Accuracy Pareto Plot

```
Y-axis: Mean MAE (lower = better)
X-axis: Log inference time (ms)
Bubble size: Model size (MB) or VRAM
Label each model; draw Pareto frontier
Expected: Hybrid system sits on or near Pareto frontier
```

### 9.4 Error Distribution Plots

- **Violin plot**: Error distribution per model across all series (shows spread and skewness).
- **QQ plots**: For top-3 models; assess distributional assumptions.
- **Residual ACF**: For hybrid models; verify residual correction removes autocorrelation.

### 9.5 Ablation Waterfall Chart

Delta MAE contributions of each component: starting from full system, show impact of removing each component one at a time (waterfall style).

### 9.6 Robustness Curves

Line charts: MAE vs. noise level / missing percentage, one line per model. Show degradation curves.

### 9.7 Foundation Model Comparison (dedicated figure)

Separate figure for paper's foundation model section: zero-shot only, all foundation models, horizon on X-axis, MAE on Y-axis, one line per model. Include error bands from multiple series.

---

## 10. XAI Evaluation

### 10.1 Layer 1: Attention Heatmap Evaluation

**Goal**: Verify that Chronos attention patterns are interpretable and align with known temporal patterns.

```python
# Extract attention weights from Chronos T5 encoder
# Aggregate across heads and layers: shape (seq_len, seq_len)
# Visualize as heatmap: which input positions most influence forecast

# Quantitative assessment:
# 1. Attention entropy: lower = more focused = more interpretable
# 2. Correlation between attention peaks and known event dates
#    (e.g., ChatGPT launch Nov 2022 → attention spike at that position)
```

**Evaluation metrics**:
- **Attention Entropy Score**: `H = -Σ a_i log(a_i)`; lower → more focused.
- **Event Alignment Score**: Pearson correlation between attention weights and binary event calendar.
- **Stability**: Variance of attention patterns across similar input windows.

### 10.2 Layer 2: SHAP Attribution Evaluation

**Goal**: Validate that SHAP values from the XGBoost corrector (Branch B) correctly identify important input features.

```python
# SHAP already computed in src/xai/explainability.py
# Additional evaluations:

# 1. SHAP consistency: run 10× with bootstrap resampling; measure SHAP value variance
# 2. Feature ranking stability: Spearman correlation of feature rankings across bootstrap runs
# 3. Sanity check: features with known high predictive power (e.g., lag-1, lag-12 for seasonal)
#    should rank highly in SHAP output

# Faithfulness test (ROAR - Remove and Retrain):
for k in [1, 3, 5]:  # remove top-k SHAP features
    model_ablated = retrain_without_features(top_k_shap_features, k)
    delta_mae = evaluate(model_ablated) - evaluate(full_model)
    # Higher delta_mae = features were truly important (faithful)
```

**Evaluation metrics**:
- **SHAP Consistency** (lower variance across bootstrap runs = more stable).
- **Faithfulness Score (ROAR)**: MAE increase when top-k SHAP features removed.
- **Feature Ranking Spearman Correlation** across 10 bootstrap runs.

### 10.3 Layer 3: Event Attribution Evaluation

**Goal**: Verify that the event attribution narrative correctly identifies real-world events that caused trend shifts.

**Protocol**:
1. Compile a ground-truth event calendar (manually curated):
   ```
   2022-11-30: ChatGPT launch → expected Google Trends spike for "ChatGPT"
   2023-03-14: GPT-4 launch → spike for "GPT-4", "LLM"
   2023-07-18: Llama 2 release → spike for "open-source LLM"
   2024-02-15: Gemini Ultra launch → spike for "Gemini AI"
   ```
2. Run event attribution on the test period; extract detected events with timestamps.
3. Compute:
   - **Precision**: Detected events that match ground truth within ±2 months.
   - **Recall**: Ground truth events detected.
   - **F1 Score**: Harmonic mean.
   - **Temporal Shift**: Mean |detected_date - true_date| in months.

**Qualitative evaluation**: Present 3–5 event attribution narratives to domain experts; rate interpretability on 1–5 Likert scale.

### 10.4 XAI Consistency Across Horizons

Test whether explanations remain consistent across forecast horizons:
- Do the same features dominate SHAP rankings for H=3 vs H=6 vs H=12?
- Does attention focus shift toward more recent observations as horizon increases?

Report: Spearman rank correlation of feature importance between horizons.

### 10.5 XAI Computational Overhead

| XAI Component | Added Inference Time | Memory Overhead |
|---------------|---------------------|-----------------|
| Attention extraction | Xms | XMB |
| SHAP computation | Xms | XMB |
| Event attribution | Xms | XMB |
| **Total XAI overhead** | **Xms** | **XMB** |

This quantifies the cost of explainability — a common reviewer concern.

---

## 11. Comparative Analysis Template

### 11.1 Per-Section Narrative for Paper

#### Best Performing Model Overall

```
Identify via: lowest mean rank across (MAE, RMSE, sMAPE) across all series and horizons.
Expected result: One of the hybrid variants or PatchTST (if well-trained).
Report: "Model X achieves the lowest mean MAE of Y (±Z) across all evaluation series,
         representing a W% improvement over the second-best model."
```

#### Where Chronos Hybrid Wins

- Scenarios where hybrid outperforms all baselines: likely short-history, structural-break, and zero-shot settings.
- Expected winning conditions: series with fewer than 36 months of training data (cold-start); series containing sudden regime shifts; domains not well-represented in trained model training sets.
- Paper claim: "The hybrid system achieves statistically significant improvement (DM p<0.05) over all baselines in W/9 series at H=6."

#### Where Chronos Hybrid Fails or Underperforms

**Honest reporting (essential for credibility)**:
- Long-history, stationary series: PatchTST or N-BEATS may dominate.
- Near-zero series: MAPE/sMAPE unstable for all models; flag explicitly.
- Very long horizons (H=12): Foundation models may struggle if context is shorter than horizon.
- Reporting failures strengthens credibility with reviewers.

#### Trade-offs vs. SOTA

| Dimension | Chronos+XGB Hybrid | PatchTST (best trained) | N-BEATS | TimesFM |
|-----------|-------------------|------------------------|---------|---------|
| Accuracy (MAE) | ? | ? | ? | ? |
| Training required | ✅ No | ❌ Yes | ❌ Yes | ✅ No |
| Inference time | Medium | Fast | Fast | Fast |
| Interpretability | ✅ Full XAI | ❌ None | ❌ None | ❌ None |
| New domain adaptation | ✅ Zero-shot | ❌ Requires retraining | ❌ Requires retraining | ✅ Zero-shot |
| Probabilistic output | ✅ Yes | ❌ Point only | ❌ Point only | ✅ Yes |

This trade-off table is a strong paper contribution.

### 11.2 Statistical Significance Summary

Present a significance matrix (all pairs):

```
              ARIMA  XGB   LSTM  NBEATS  PatchTST  Chr-L  Chr-L+XGB
ARIMA           –    ns    *     **      **        **     ***
XGBoost         –     –    ns    *       **        *      **
LSTM            –     –     –    ns      *         ns     *
N-BEATS         –     –     –     –      ns        ns     *
PatchTST        –     –     –     –       –        ns     ns
Chronos-Large   –     –     –     –       –         –     *
Chr-L+XGB       –     –     –     –       –         –      –

* p<0.05  ** p<0.01  *** p<0.001  ns = not significant (DM test, H=6)
```

---

## 12. Success Criteria

### 12.1 Minimum Bar (Required for a Credible Contribution)

| Criterion | Threshold |
|-----------|-----------|
| Hybrid > Raw Chronos | ≥5% MAE reduction in ≥6/9 series at H=6 |
| DM test significance | p < 0.05 vs. ARIMA, XGBoost, Prophet in ≥5/9 series |
| XAI faithfulness | ROAR delta MAE > 0 for top-3 SHAP features |
| Event alignment | F1 > 0.6 for event attribution vs. ground truth calendar |
| Robustness | <20% MAE degradation at 10% noise injection |

### 12.2 Strong Bar (Target for Top-Tier Venue)

| Criterion | Threshold |
|-----------|-----------|
| Hybrid > PatchTST or N-BEATS | ≥ competitive (within 10% MAE) in ≥5/9 series |
| Foundation model comparison | Chronos-Large hybrid wins vs. Lag-Llama, Moirai-Base in ≥6/9 series |
| DM significance vs. all baselines | p < 0.05 for all classical + ML models |
| Structural break robustness | Best or second-best model under break simulation |
| Short history (cold-start) | Best zero-shot model for history ≤ 24 months |
| SHAP consistency | Spearman rank correlation ≥ 0.85 across bootstrap runs |
| Event F1 | ≥ 0.70 |

### 12.3 Stretch Goals (Exceptional Paper)

| Criterion | Threshold |
|-----------|-----------|
| Hybrid ≥ PatchTST statistically | DM p < 0.05 vs. PatchTST in ≥5/9 series |
| Pareto-optimal | On accuracy-efficiency Pareto frontier |
| MCS membership | Included in Model Confidence Set (10% level) |
| Expert XAI rating | Mean Likert score ≥ 4.0/5.0 from domain experts |

---

## 13. Reproducibility Checklist

### 13.1 Code & Environment

- [ ] All random seeds fixed: `np.random.seed(42)`, `torch.manual_seed(42)`, `random.seed(42)`
- [ ] `requirements.txt` pinned to exact versions (e.g., `torch==2.1.0`, `chronos-forecasting==1.2.0`)
- [ ] `conda/pip` environment export committed to repo: `pip freeze > requirements_locked.txt`
- [ ] Docker or conda `environment.yml` provided for full reproduction
- [ ] Python version specified: `python==3.10.x`
- [ ] GPU/CPU configuration documented (CUDA version, GPU model)

### 13.2 Data

- [ ] Google Trends data snapshots committed to `data/raw/` or downloadable via provided script
- [ ] arXiv/GitHub data collection scripts provided with exact query parameters
- [ ] Train/test split dates hardcoded in config: `TRAIN_END = '2022-12-31'`, `TEST_START = '2023-01-01'`
- [ ] Random seed for data augmentation/bootstrap fixed
- [ ] Data preprocessing logged: each step recorded in `preprocessing_log.json`

### 13.3 Models

- [ ] Chronos model version pinned: `amazon/chronos-t5-large` at specific commit/revision
- [ ] All trained model checkpoints saved and included or uploadable to HuggingFace Hub
- [ ] Hyperparameters documented in `configs/model_config.yaml`
- [ ] Hyperparameter tuning ranges and selected values documented
- [ ] Cross-validation fold indices saved: `data/cv_folds.pkl`

### 13.4 Results

- [ ] All raw prediction arrays saved: `results/core_benchmark/`
- [ ] All metric computations reproducible from saved prediction arrays (separate script)
- [ ] Statistical test results (`DM_tests.csv`, `MCS_results.csv`) saved
- [ ] Figures generated by committed scripts (not manually edited)
- [ ] All experiment configs saved as YAML alongside result files

### 13.5 Paper-Specific

- [ ] Main results table reproduced from `aggregated/core_benchmark.csv` with a single script
- [ ] All claims in paper mapped to specific rows/columns of result tables
- [ ] Compute budget documented: total GPU-hours for all experiments
- [ ] Limitations and failure cases documented honestly

---

## 14. Practical Execution Strategy (Pro Tips)

### 14.1 Recommended Execution Order

```
Phase 1 (Day 1–2): Classical + ML baselines
  → ARIMA, ETS, Prophet, XGBoost, LightGBM
  → Fast; establishes baseline metrics quickly
  → Confirm pipeline is working before heavy compute

Phase 2 (Day 3–4): Foundation model comparison
  → Chronos-Small, Chronos-Base, Chronos-Large (zero-shot)
  → Establish the raw Chronos performance floor
  → Add TimesFM and Lag-Llama (zero-shot; no training needed)

Phase 3 (Day 5–6): Hybrid system evaluation
  → Chronos+ARIMA, Chronos+XGBoost
  → Core contribution; run thoroughly

Phase 4 (Day 7–9): Deep learning + Transformer baselines
  → LSTM, N-BEATS, PatchTST
  → Most compute-intensive; run in parallel if multi-GPU available
  → N-HiTS and TCN optional if time allows

Phase 5 (Day 10): Ablations + Robustness
  → Run ablation loop (fast; reuses trained models)
  → Robustness / noise injection tests

Phase 6 (Day 11): XAI evaluation
  → Attention, SHAP, event attribution
  → Statistical significance tests (DM, MCS, Wilcoxon)

Phase 7 (Day 12): Visualization + Paper tables
  → Generate all figures
  → Compile final result tables
```

### 14.2 Models to Run Locally (Priority Order)

| Priority | Model | Est. Time (per series) |
|----------|-------|----------------------|
| 🔴 Must | ARIMA, ETS, Prophet | <1 min |
| 🔴 Must | XGBoost, LightGBM | <2 min |
| 🔴 Must | Chronos-Small/Base/Large | 1–5 min (GPU) |
| 🔴 Must | Chronos+ARIMA, Chronos+XGB | 2–8 min (GPU) |
| 🟡 High | LSTM | 10–20 min (GPU) |
| 🟡 High | N-BEATS | 20–40 min (GPU) |
| 🟡 High | PatchTST | 30–60 min (GPU) |
| 🟢 Optional | TimesFM, Lag-Llama, Moirai-Base | 2–10 min (GPU) |
| 🟢 Optional | N-HiTS, TCN | 20–40 min (GPU) |
| 🟢 Optional | Autoformer | 30–60 min (GPU) |

### 14.3 Models to Skip (with Reason)

| Model | Reason to Skip |
|-------|---------------|
| FEDformer | Superseded by PatchTST; cite benchmark results from published literature instead |
| Informer | Outdated; PatchTST is strictly stronger; waste of compute |
| TimeGPT (full benchmark) | API-only; limited to 50–100 calls for spot comparison; do not include in primary table |
| Moirai-Large (full) | Requires substantial VRAM for full-scale test; use Moirai-Base instead |
| T5-XL / GPT-based LLM forecasters | Not reproducible without multi-GPU cluster; cite MOIRAI/TimesFM papers for reference |

### 14.4 API Strategy for TimeGPT

```python
# Targeted TimeGPT evaluation (minimize API calls)
from nixtla import NixtlaClient

client = NixtlaClient(api_key='YOUR_KEY')  # Free tier: 50 calls/month

# Run ONLY on 3 representative series × 3 horizons = 9 calls
TIMEGPT_SERIES = ['chatgpt', 'llm', 'generative_ai']
for series in TIMEGPT_SERIES:
    for horizon in [3, 6, 12]:
        forecast = client.forecast(df=train_df[series], h=horizon, freq='MS')
        log_results('timegpt', series, horizon, forecast)

# In paper: mark as "Reference (API)" — separate column from locally-run models
# OR: cite published Nixtla benchmark results for equivalent task settings
```

### 14.5 Fair Comparison Rules (MANDATORY)

All models must adhere to:

1. **Same data**: Identical train/test splits; same preprocessing pipeline output.
2. **Same horizons**: H=3, 6, 12 for all models without exception.
3. **Same evaluation**: All metrics computed by the same `utils/metrics.py` functions.
4. **No target leakage**: Zero-shot models receive only historical context ending at `TRAIN_END`; no test data visible.
5. **Same scaling**: All metrics reported in original scale (inverse-transform before metric computation for normalized models).
6. **Same series**: All models evaluated on all 9 series — no cherry-picking.
7. **Statistical tests**: DM test uses the same error sequences; no recomputation after observing results.

### 14.6 Compute Budget Estimate

| Phase | Est. GPU Hours |
|-------|---------------|
| Classical + ML | ~0.1h (CPU) |
| Foundation models (zero-shot) | ~2h |
| Hybrid system | ~3h |
| DL: LSTM + N-BEATS + PatchTST | ~8h |
| Optional DL (N-HiTS, TCN) | ~4h |
| Optional Foundation (TimesFM, Lag-Llama, Moirai) | ~3h |
| Ablations | ~4h |
| Robustness tests | ~3h |
| XAI evaluation | ~2h |
| **Total (core only)** | **~13h** |
| **Total (full with optional)** | **~25h** |

Feasible on a single NVIDIA RTX 3090/4090 (24GB) over 2–3 days of sequential execution.

---

*End of Evaluation Plan — Version 1.0*
*System: Explainable Zero-Shot AI Adoption Forecasting Platform*
*Standard: NeurIPS-Ready | Feasibility-Aware | Reproducible*
