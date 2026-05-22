import json

# Load historical data
with open('results/7b147d87-ad3d-489a-aa86-0633aa2e5a33/chronos/historical_data.json', 'r') as f:
    data = json.load(f)

print("=" * 80)
print("TRAINING DATA USED BY CHRONOS MODEL")
print("=" * 80)

print("\n📊 ChatGPT (Google Trends Data)")
print("-" * 80)
hist = data['ChatGPT']
for date, val in zip(hist['dates'], hist['values']):
    print(f"  {date}: {val:.6f}")

print(f"\n✓ Model trained on {len(hist['dates'])} historical data points")
print("✓ Then predicted next 6 months into the future")

print("\n" + "=" * 80)
print("KEY INSIGHT:")
print("=" * 80)
print("The model saw ChatGPT spike to 1.0 in Jan 2023 (ChatGPT launch)")
print("Then drop to 0.036 by Oct 2023")
print("So it predicted continued decline in the next 6 months")
print("=" * 80)
