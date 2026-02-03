import pandas as pd
import matplotlib.pyplot as plt
import json

INPUT_FILE = "data/processed/narrative_evolution.json"
OUTPUT_FILE = "outputs/cluster_timeline.png"

# Load the narrative evolution data
try:
    with open(INPUT_FILE, "r") as f:
        data = json.load(f)
except FileNotFoundError:
    print(f"Error: {INPUT_FILE} not found. Please run track_mutations.py first.")
    exit(1)

# Flatten the hierarchical data for plotting
plot_data = []

for cluster in data:
    cluster_id = cluster["cluster_id"]
    # narrative_label = f"Cluster {cluster_id}" 
    
    for event in cluster["timeline"]:
        plot_data.append({
            "cluster_id": cluster_id,
            "date": pd.to_datetime(event["date"]),
            "sentence": event["sentence"]
        })

if not plot_data:
    print("No data to visualize.")
    exit()

df = pd.DataFrame(plot_data)

plt.figure(figsize=(12, 8))

# Get top 5 largest clusters or all if less
top_clusters = df["cluster_id"].value_counts().head(10).index
filtered_df = df[df["cluster_id"].isin(top_clusters)]

for cid in filtered_df["cluster_id"].unique():
    cluster_points = filtered_df[filtered_df["cluster_id"] == cid]
    plt.scatter(
        cluster_points["date"],
        [cid] * len(cluster_points),
        alpha=0.6,
        s=30,
        label=f"Cluster {cid}"
    )

plt.xlabel("Date")
plt.ylabel("Cluster ID")
plt.title("Evolution of Top 10 Misinformation Narratives")
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
plt.grid(True, linestyle='--', alpha=0.3)
plt.tight_layout()

# Ensure output dir exists
import os
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

plt.savefig(OUTPUT_FILE)
print(f"Timeline visualization saved to {OUTPUT_FILE}")
# plt.show() # Commented out to avoid display issues in non-interactive environments

