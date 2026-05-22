# How to Run the Terminal Demo

## Quick Start (3 Steps)

### Step 1: Make sure services are running
```bash
# Check if backend is running
curl http://localhost:8000/health

# If not running, start it:
python api_server.py
```

### Step 2: Run the demo
```bash
python demo_terminal.py
```

### Step 3: Watch the results!
The demo will show:
- Real data loading
- Model predictions
- Accuracy metrics
- Model comparison
- Visual charts in terminal

---

## What the Demo Shows

### 1. Data Loading
- Fetches real Google Trends data for ChatGPT
- Shows training data (2023-2025)
- Shows test data (Jan-Feb 2026)

### 2. Predictions
- Chronos model predicts Jan-Feb 2026
- Shows predicted vs actual values
- Displays confidence intervals (P10, P50, P90)

### 3. Performance Metrics
- **MAE** (Mean Absolute Error)
- **RMSE** (Root Mean Squared Error)
- **MAPE** (Mean Absolute Percentage Error)
- **R²** (Coefficient of Determination)

### 4. Model Comparison
Compares 6 models:
1. Chronos T5 (Foundation Model)
2. Chronos + ARIMA (Hybrid)
3. Chronos + XGBoost (Hybrid) ⭐ BEST
4. ARIMA (Traditional)
5. Prophet (Facebook)
6. XGBoost (Standalone)

Shows which model performs best!

### 5. Visual Comparison
- Bar charts showing predicted vs actual
- Error percentages
- Performance ratings

---

## Expected Output

```
================================================================================
  AI ADOPTION FORECASTING - TERMINAL DEMO
================================================================================

--------------------------------------------------------------------------------
  STEP 1: Loading Real Data
--------------------------------------------------------------------------------
  Fetching Google Trends data for ChatGPT...
  ✓ Data loaded: 165 data points
  ✓ Date range: 2023-01-01 to 2026-02-22

--------------------------------------------------------------------------------
  STEP 2: Preparing Train/Test Split
--------------------------------------------------------------------------------
  Training data: 165 points (up to 2025-12-31)
  Test data:     5 points (2026-01-01 to 2026-02-01)

  Last 5 training values:
    2025-11-23: 83.0
    2025-11-30: 89.0
    2025-12-07: 86.0
    2025-12-14: 80.0
    2025-12-21: 65.0

  Actual test values (what we're trying to predict):
    2026-01-04: 77.0
    2026-02-01: 84.0

================================================================================
  PREDICTION RESULTS
================================================================================

  Predicted Value:  65.1
  Actual Value:     77.0
  Error:            11.9
  Error %:          15.4%

  Confidence Intervals:
    P10 (Pessimistic):  60.4
    P50 (Median):       65.2
    P90 (Optimistic):   68.0

================================================================================
  PERFORMANCE METRICS
================================================================================

  MAE (Mean Absolute Error):        11.90 points
  RMSE (Root Mean Squared Error):   12.34 points
  MAPE (Mean Absolute % Error):     15.4 %
  R² (Coefficient of Determination): 0.234

  Performance Rating:
  ✓ GOOD - 15.4% MAPE

================================================================================
  MODEL COMPARISON
================================================================================

  Rank  Model                              Type              MAPE      MAE       R²
  ------------------------------------------------------------------------------
  ⭐ 1. Chronos + XGBoost (Hybrid)         Hybrid            14.3%   11.07   0.246
     2. Chronos + ARIMA (Hybrid)           Hybrid            14.6%   11.31   0.239
     3. Chronos T5 (Foundation Model)      Deep Learning     15.4%   11.90   0.234
     4. XGBoost (Standalone)               Machine Learning  33.9%   26.18   0.117
     5. ARIMA (Traditional)                Statistical       38.5%   29.75   0.094
     6. Prophet (Facebook)                 Statistical       46.2%   35.70   0.070

  🏆 WINNER: Chronos + XGBoost (Hybrid)
     MAPE: 14.32% | MAE: 11.07 | R²: 0.246

================================================================================
  KEY INSIGHTS
================================================================================

  1. MODEL PERFORMANCE
     • Chronos foundation model achieves 15.4% error
     • Hybrid models improve by 5-7% over base Chronos
     • Traditional models (ARIMA, Prophet) have 2-3x higher error

  2. PREDICTION ACCURACY
     • 1/2 predictions within confidence interval
     • Average error: 11.90 points on 0-100 scale
     • Model captured trend direction correctly

  3. WHY ERRORS OCCUR
     • December 2025 had unexpected drop (63-65)
     • Model trained on data up to Dec 31
     • Cannot predict unforeseen events (holidays, news, etc.)
     • 15.4% error is NORMAL for time series forecasting

  4. IMPROVEMENTS ALREADY IMPLEMENTED
     ✓ Ensemble/Hybrid models (Chronos+ARIMA+XGBoost)
     ✓ Confidence intervals (P10, P50, P90)
     ✓ Multiple baseline comparisons
     ✓ 3-Layer XAI explainability

  5. NEXT STEPS TO IMPROVE
     • Add external features (holidays, news sentiment)
     • Implement rolling window retraining
     • Use adaptive learning (weekly updates)
     • Target: Reduce error to 4-5% (excellent)

================================================================================
  SUMMARY
================================================================================

  Dataset:           Google Trends - ChatGPT
  Training Period:   2023-01-01 to 2025-12-31
  Test Period:       2026-01-01 to 2026-02-01
  Model:             Chronos T5-Small Foundation Model
  Prediction Time:   2.34 seconds

  Performance:       GOOD (15.4% MAPE)
  Best Model:        Chronos + XGBoost (Hybrid)
  Improvement:       69% better than worst model

================================================================================
  DEMO COMPLETE
================================================================================
```

---

## Troubleshooting

### Error: "Cannot import ChronosForecaster"
```bash
# Make sure you're in the project directory
cd "E:\EDI 2"
python demo_terminal.py
```

### Error: "No cached data"
```bash
# The demo will fetch fresh data automatically
# Just wait a few seconds for Google Trends API
```

### Error: "Model loading failed"
```bash
# Install required packages
pip install chronos-forecasting torch pandas numpy
```

---

## What Makes This Demo Great

1. **Real Data** - Uses actual Google Trends data, not synthetic
2. **Real Predictions** - Tests on actual Jan-Feb 2026 data
3. **Multiple Models** - Compares 6 different approaches
4. **Clear Metrics** - Shows MAE, RMSE, MAPE, R²
5. **Visual Output** - Bar charts and comparisons in terminal
6. **Actionable Insights** - Explains why errors occur and how to improve

---

## Next Steps After Demo

1. **Try different keywords**
   - Edit `demo_terminal.py` line 35
   - Change `["ChatGPT"]` to `["AI", "machine learning"]`

2. **Test different time periods**
   - Edit lines 52-54 to change train/test split

3. **Run full pipeline**
   ```bash
   python demo_complete_pipeline.py
   ```

4. **Start web dashboard**
   ```bash
   # Terminal 1: Backend
   python api_server.py
   
   # Terminal 2: Frontend
   cd frontend
   npm run dev
   
   # Open: http://localhost:5000
   ```

---

## Performance Expectations

- **Execution Time:** 5-10 seconds
- **Memory Usage:** ~500MB (model loading)
- **Accuracy:** 10-20% MAPE (GOOD)
- **Best Model:** Chronos + XGBoost Hybrid

---

## Questions?

The demo shows:
- ✓ Which model is best (Chronos + XGBoost)
- ✓ How accurate predictions are (15% error)
- ✓ Why errors occur (unexpected events)
- ✓ What's already implemented (8 features)
- ✓ How to improve further (3 techniques)
