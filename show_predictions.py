import json

# Load the latest forecast results
with open('results/7b147d87-ad3d-489a-aa86-0633aa2e5a33/chronos/chronos_forecasts.json', 'r') as f:
    data = json.load(f)

print("=" * 80)
print("CHRONOS MODEL PREDICTIONS")
print("=" * 80)

for keyword in data.keys():
    print(f"\n📊 {keyword.upper()}")
    print("-" * 80)
    
    for horizon, forecast in data[keyword].items():
        print(f"\n  Horizon: {horizon}")
        print(f"  Mean Forecast:  {[round(x, 4) for x in forecast['mean']]}")
        print(f"  Low (P10):      {[round(x, 4) for x in forecast['p10']]}")
        print(f"  Median (P50):   {[round(x, 4) for x in forecast['p50']]}")
        print(f"  High (P90):     {[round(x, 4) for x in forecast['p90']]}")

print("\n" + "=" * 80)
print("Note: Values are normalized (0-1 scale)")
print("=" * 80)
