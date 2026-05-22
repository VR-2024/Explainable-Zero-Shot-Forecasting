# Explainable Zero-Shot AI Adoption Forecasting

A complete 7-stage pipeline for forecasting AI adoption trends using Amazon's Chronos T5-Large foundation model with dual hybrid residual correction and integrated XAI.

## Features

- **Zero-shot forecasting** with Chronos T5-Large (710M parameters)
- **Dual hybrid residual correction** (Chronos+ARIMA, Chronos+XGBoost)
- **3-layer XAI pipeline** (attention heatmaps, Window-SHAP, event attribution)
- **Multi-source data** (Google Trends + arXiv submissions)
- **Comprehensive evaluation** with 5 baseline models

## Pipeline Architecture

1. **Data Ingestion** - Google Trends (pytrends) + arXiv API
2. **Preprocessing** - Spline smoothing, outlier removal, stationarity testing
3. **Baseline Models** - ARIMA, Prophet, LSTM, Transformer, XGBoost
4. **Chronos Core** - T5-Large zero-shot forecasting with attention extraction
5. **Hybrid Correction** - Dual residual correction branches
6. **XAI Pipeline** - 3-layer interpretability (attention + SHAP + events)
7. **Evaluation** - Statistical testing with Diebold-Mariano

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```python
from src.pipeline import AIAdoptionForecaster

forecaster = AIAdoptionForecaster()
results = forecaster.run_full_pipeline()
```

## Project Structure

```
├── src/
│   ├── data/           # Data ingestion and preprocessing
│   ├── models/         # Baseline and Chronos models
│   ├── hybrid/         # Residual correction branches
│   ├── xai/           # 3-layer XAI pipeline
│   ├── evaluation/    # Metrics and statistical testing
│   └── pipeline.py    # Main orchestrator
├── data/              # Raw and processed datasets
├── results/           # Forecasts and evaluation outputs
└── notebooks/         # Analysis and visualization
```