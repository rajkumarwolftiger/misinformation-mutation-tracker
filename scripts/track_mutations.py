import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.cluster import AgglomerativeClustering
import json
import os
import numpy as np
from datetime import datetime

INPUT_FILE = "data/processed/filtered_claims.json"
OUTPUT_FILE = "data/processed/narrative_evolution.json"

def track_mutations():
    print("Loading data...")
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found.")
        return

    try:
        df = pd.read_json(INPUT_FILE, orient="records")
    except ValueError:
        try:
             df = pd.read_json(INPUT_FILE, lines=True)
        except Exception as e:
            print(f"Error reading JSON: {e}")
            return

    if df.empty:
        print("No data found.")
        return

    sentences = df["sentence"].tolist()
    timestamps = df["timestamp"].tolist()
    post_ids = df["post_id"].tolist()

    print(f"Loaded {len(sentences)} sentences. Generating embeddings...")
    # Use a lightweight model for speed/memory efficiency
    model = SentenceTransformer('all-MiniLM-L6-v2')
    embeddings = model.encode(sentences, show_progress_bar=True)

    print("Clustering sentences...")
    # Distance threshold 0.35 for cosine distance (similarity ~0.65)
    clustering_model = AgglomerativeClustering(
        n_clusters=None, 
        distance_threshold=0.35, 
        metric='cosine', 
        linkage='average'
    )
    clustering_model.fit(embeddings)
    cluster_assignment = clustering_model.labels_

    df["cluster"] = cluster_assignment

    # Group by cluster and analyze evolution
    evolution_data = []

    grouped = df.groupby("cluster")
    print(f"Found {len(grouped)} clusters.")
    
    for cluster_id, group in grouped:
        if len(group) < 3: # Ignore very small clusters
            continue

        # Sort by time
        group = group.sort_values("timestamp")
        
        # Convert timestamps (assuming ms) to readable dates
        min_ts = group["timestamp"].min()
        max_ts = group["timestamp"].max()
        
        if pd.api.types.is_datetime64_any_dtype(group["timestamp"]):
             start_date = min_ts.strftime('%Y-%m-%d')
             end_date = max_ts.strftime('%Y-%m-%d')
             
             timeline_events = []
             for _, row in group.iterrows():
                 timeline_events.append({
                     "date": row["timestamp"].strftime('%Y-%m-%d'),
                     "sentence": row["sentence"],
                     "post_id": row["post_id"]
                 })
        else:
            # Handle numeric timestamps
            unit = 'ms' if min_ts > 10**11 else 's'
            start_date = pd.to_datetime(min_ts, unit=unit).strftime('%Y-%m-%d')
            end_date = pd.to_datetime(max_ts, unit=unit).strftime('%Y-%m-%d')

            timeline_events = []
            for _, row in group.iterrows():
                 ts = row["timestamp"]
                 date_str = pd.to_datetime(ts, unit=unit).strftime('%Y-%m-%d')
                 timeline_events.append({
                     "date": date_str,
                     "sentence": row["sentence"],
                     "post_id": row["post_id"]
                 })

        evolution_entry = {
            "cluster_id": int(cluster_id),
            "size": int(len(group)),
            "start_date": start_date,
            "end_date": end_date,
            "representative_sentences": group["sentence"].head(3).tolist(),
            "timeline": timeline_events
        }
        
        evolution_data.append(evolution_entry)

    # Sort clusters by size (descending)
    evolution_data.sort(key=lambda x: x["size"], reverse=True)

    # Save
    with open(OUTPUT_FILE, "w") as f:
        json.dump(evolution_data, f, indent=4)
    
    print(f"Saved {len(evolution_data)} significant narrative clusters to {OUTPUT_FILE}")

if __name__ == "__main__":
    track_mutations()
