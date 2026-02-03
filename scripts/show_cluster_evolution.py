import pandas as pd
import json

INPUT_FILE = "data/processed/narrative_evolution.json"

try:
    with open(INPUT_FILE, "r") as f:
        data = json.load(f)
except FileNotFoundError:
    print(f"Error: {INPUT_FILE} not found.")
    exit(1)

if not data:
    print("No data found.")
    exit()

# Find largest cluster
largest_cluster = max(data, key=lambda x: x["size"])
# Or pick one with good spread? Largest is fine.

print(f"\nShowing evolution for Cluster {largest_cluster['cluster_id']} (Size: {largest_cluster['size']})")
print(f"Representative: {largest_cluster['representative_sentences'][0]}\n")

# Sort timeline by date
timeline = sorted(largest_cluster["timeline"], key=lambda x: x["date"])

samples = [
    timeline[0],
    timeline[len(timeline)//2],
    timeline[-1]
]

for item in samples:
    print(f"[{item['date']}] {item['sentence']}")
