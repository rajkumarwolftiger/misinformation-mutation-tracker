import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.cluster import DBSCAN
import numpy as np

INPUT_FILE = "data/processed/filtered_claims.json"
OUTPUT_FILE = "data/processed/clustered_claims.json"

# Load data
df = pd.read_json(INPUT_FILE, lines=True)

sentences = df["sentence"].tolist()

# Sentence embeddings
model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = model.encode(sentences, show_progress_bar=True)

# Clustering (DBSCAN finds natural groups)
clustering = DBSCAN(
    eps=0.35,        # similarity threshold (tune if needed)
    min_samples=5,   # minimum cluster size
    metric="cosine"
).fit(embeddings)

df["cluster_id"] = clustering.labels_

# Remove noise points (-1)
df = df[df["cluster_id"] != -1]

# Sort by time within clusters
df = df.sort_values(by=["cluster_id", "timestamp"])

df.to_json(OUTPUT_FILE, orient="records", lines=True)

print(f"Total clustered claims: {len(df)}")
print(f"Number of clusters: {df['cluster_id'].nunique()}")
