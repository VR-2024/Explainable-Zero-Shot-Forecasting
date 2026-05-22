# 📊 How to Verify Prediction Accuracy

## Quick Answer

To check if predictions are true or close to true, you need to:

1. **Compare with historical patterns** (automatic)
2. **Wait for actual future data** (manual)
3. **Use evaluation metrics** (MAE, MAPE, RMSE, R²)

---

## Method 1: Automatic Reasonableness Check ✅

**What it does:** Checks if forecasts are within reasonable range based on historical data

**How to use:**
```bash
python check_prediction_accuracy.py <job_id>
```

**Example:**
```bash
python check_prediction_accuracy.py b9b46611-4f8e-4e2b-9a2f-5b9852e9c43a
```

**What it shows:**
- ✅ Forecast is in reasonable range (within 3 standard deviations)
- ⚠️ Forecast may be outside reasonable range (unusual prediction)
- Forecast values vs historical values
- Range and mean comparisons

**Interpretation:**
- If ✅ appears: Prediction follows historical patterns
- If ⚠️ appears: Prediction is unusual (could be breakthrough or error)

---

## Method 2: Compare with Actual Future Data 🎯

**What it does:** Calculates exact accuracy when you have real future data

**When to use:** After the forecast period has passed and you have actual data

### Step 1: Collect Actual Data

Wait until the forecast period ends, then collect the actual values.

**Example:** If you forecasted Nov 2023 - Apr 2024, wait until Apr 2024 and collect:
- Actual Google Trends values
- Actual arXiv paper counts
- Any other metrics you forecasted

### Step 2: Create Comparison Script

```python
# compare_actual.py
from check_prediction_accuracy import compare_with_actual_future

# Your actual data (replace with real values)
actual_data = {
    'ChatGPT': [0.65, 0.67, 0.69, 0.71, 0.73, 0.75],  # 6 months actual
    'artificial intelligence': [0.82, 0.83, 0.84, 0.85, 0.86, 0.87],
    'machine learning': [0.75, 0.76, 0.77, 0.78, 0.79, 0.80],
}

# Compare with your forecast
job_id = "b9b46611-4f8e-4e2b-9a2f-5b9852e9c43a"
compare_with_actual_future(job_id, actual_data)
```

### Step 3: Run Comparison

```bash
python compare_actual.py
```

### Step 4: Interpret Results

**Metrics Explained:**

1. **MAE (Mean Absolute Error)**
   - Lower is better
   - Average difference between predicted and actual
   - Example: MAE = 0.05 means average error of 5%

2. **MAPE (Mean Absolute Percentage Error)**
   - Lower is better
   - Percentage error
   - Example: MAPE = 10% means 10% average error

3. **RMSE (Root Mean Squared Error)**
   - Lower is better
   - Penalizes large errors more
   - Example: RMSE = 0.08 means typical error of 8%

4. **R² (R-squared)**
   - Higher is better (max 1.0)
   - How well predictions explain variance
   - 1.0 = perfect, 0.8+ = good, 0.5- = poor

5. **Accuracy Percentage**
   - Higher is better
   - 100% - MAPE
   - Example: 90% accuracy = very good

**Accuracy Ratings:**
- 90%+ = ✅ Excellent prediction
- 80-90% = ✅ Good prediction
- 70-80% = ⚠️ Fair prediction
- <70% = ❌ Poor prediction

---

## Method 3: Use Built-in Evaluation Metrics 📈

Your system automatically evaluates predictions during training.

### Check Evaluation Results

```bash
# View evaluation summary
type results\<job_id>\evaluation\evaluation_results.json

# View Chronos evaluation
type results\<job_id>\chronos\chronos_evaluation.json

# View summary report
type results\<job_id>\summary_report.txt
```

### What to Look For

**In evaluation_results.json:**
```json
{
  "Chronos_Base": {
    "ChatGPT": {
      "6m": {
        "metrics": {
          "MAE": 0.0174,      // Lower is better
          "RMSE": 0.0234,     // Lower is better
          "MAPE": 8.5,        // Lower is better (%)
          "R2": 0.92          // Higher is better (max 1.0)
        }
      }
    }
  }
}
```

**Good Values:**
- MAE < 0.1
- RMSE < 0.15
- MAPE < 15%
- R² > 0.8

---

## Method 4: Visual Inspection 👁️

### Check Forecast Charts in Dashboard

1. Open dashboard: http://localhost:5000
2. Run a forecast
3. Look at the chart

**What to check:**
- ✅ Smooth continuation of historical trend
- ✅ Confidence intervals (P10-P90) are reasonable
- ✅ No sudden jumps or drops
- ❌ Negative values (impossible for normalized data)
- ❌ Values > 1.0 (impossible for normalized data)
- ❌ Flat line when history shows variation

### Compare Multiple Keywords

Run forecasts for related keywords and check if they make sense together:

```
ChatGPT trend ↑ → Should correlate with AI trend ↑
Machine Learning ↑ → Should correlate with AI papers ↑
```

---

## Method 5: Cross-Validation 🔄

### Run Multiple Forecasts

Test the model's consistency:

```bash
# Run forecast 1
python test_connection.py

# Run forecast 2 (same parameters)
python test_connection.py

# Run forecast 3
python test_connection.py
```

**Check:**
- Results should be similar (not identical due to model randomness)
- If wildly different → model is unstable
- If very similar → model is reliable

---

## Real-World Example

### Scenario: Forecasting ChatGPT Interest

**Historical Data (2022-2023):**
- Nov 2022: 0.10 (ChatGPT launch)
- Dec 2022: 0.85 (viral growth)
- Jan 2023: 1.00 (peak interest)
- Feb 2023: 0.75 (stabilizing)
- Mar 2023: 0.65 (steady)

**Forecast (Apr-Sep 2023):**
- Apr 2023: 0.62 (predicted)
- May 2023: 0.60 (predicted)
- Jun 2023: 0.58 (predicted)

**Actual Data (collected later):**
- Apr 2023: 0.64 (actual)
- May 2023: 0.61 (actual)
- Jun 2023: 0.59 (actual)

**Accuracy Calculation:**
```
MAE = |0.62-0.64| + |0.60-0.61| + |0.58-0.59| / 3 = 0.0133
MAPE = (2/64 + 1/61 + 1/59) / 3 * 100 = 1.7%
Accuracy = 100% - 1.7% = 98.3% ✅ Excellent!
```

---

## Tips for Better Predictions

### 1. Use More Historical Data
- More data = better patterns
- Minimum: 12 months
- Recommended: 24+ months

### 2. Choose Relevant Keywords
- Use specific terms (e.g., "ChatGPT" not "AI")
- Multiple related keywords for validation

### 3. Consider External Events
- Check AI events timeline (data/ai_events.json)
- Major releases affect trends
- Regulatory changes impact adoption

### 4. Update Regularly
- Re-run forecasts monthly
- Compare predictions vs actual
- Adjust if consistently off

### 5. Use Confidence Intervals
- P10-P90 range shows uncertainty
- Wider range = less confident
- Narrower range = more confident

---

## Common Issues

### Issue 1: All Predictions are Zero
**Cause:** Historical data is all zeros
**Solution:** Use different keyword with actual data

### Issue 2: Predictions Outside 0-1 Range
**Cause:** Data not normalized properly
**Solution:** Check preprocessing step

### Issue 3: Wildly Different Each Run
**Cause:** Model instability or insufficient data
**Solution:** Use more historical data or different model

### Issue 4: Predictions Don't Match Reality
**Cause:** 
- Insufficient training data
- Major unexpected events
- Wrong keywords chosen

**Solution:**
- Collect more data
- Include event data
- Validate keyword relevance

---

## Quick Reference

### Check Prediction Quality

```bash
# 1. Run forecast
python test_connection.py

# 2. Check reasonableness
python check_prediction_accuracy.py <job_id>

# 3. View results
type results\<job_id>\summary_report.txt

# 4. Compare with actual (when available)
python compare_actual.py
```

### Good Prediction Indicators

✅ MAE < 0.1
✅ MAPE < 15%
✅ R² > 0.8
✅ Forecast follows historical trend
✅ Confidence intervals are reasonable
✅ Values in valid range (0-1)

### Bad Prediction Indicators

❌ MAE > 0.3
❌ MAPE > 30%
❌ R² < 0.5
❌ Sudden jumps or drops
❌ Negative values
❌ Flat line predictions

---

## Summary

**To verify predictions:**

1. **Immediately:** Run `check_prediction_accuracy.py` to check reasonableness
2. **After forecast period:** Collect actual data and calculate exact accuracy
3. **Continuously:** Monitor MAE, MAPE, RMSE, R² metrics
4. **Visually:** Check dashboard charts for sanity
5. **Comparatively:** Run multiple forecasts and check consistency

**Good accuracy = 80%+ (MAPE < 20%)**

**Your Chronos model is working! Now you can verify its predictions using these methods.** 🎯
