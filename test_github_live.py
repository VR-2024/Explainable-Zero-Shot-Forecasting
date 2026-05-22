"""Quick live test of GitHub ingestion with the token."""
from dotenv import load_dotenv
load_dotenv()

import sys, logging
sys.path.insert(0, '.')
logging.basicConfig(level=logging.INFO, format='%(levelname)s - %(message)s')

import pandas as pd
from src.data.github_ingestion import GitHubAIIngester

ingester = GitHubAIIngester()
print(f"Token loaded: {bool(ingester.api_token)}")
print(f"Token preview: {ingester.api_token[:15]}..." if ingester.api_token else "NO TOKEN")
print()

# Test 3 months, 2 topics
topics = ['artificial-intelligence', 'machine-learning']
dates = pd.date_range('2024-01-01', '2024-03-01', freq='MS')

results = {}
all_ok = True
for topic in topics:
    results[topic] = []
    for date in dates:
        end = date + pd.DateOffset(months=1) - pd.DateOffset(days=1)
        count = ingester._fetch_repo_count(
            topic,
            date.strftime('%Y-%m-%d'),
            end.strftime('%Y-%m-%d')
        )
        results[topic].append(count)
        status = "OK" if count > 0 else "ZERO"
        print(f"  [{status}] {topic} | {date.strftime('%Y-%m')} -> {count} repos")
        if count == 0:
            all_ok = False

df = pd.DataFrame(results, index=dates)
print()
print("Result DataFrame:")
print(df.to_string())
print()
if all_ok:
    print("STATUS: GitHub ingestion is WORKING correctly!")
else:
    print("STATUS: Some values returned 0 - check token or API limits")
