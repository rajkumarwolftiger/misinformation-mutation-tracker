import pandas as pd
import nltk
import re

import os

INPUT_FILE = "data/raw/reddit_posts.json"
OUTPUT_FILE = "data/processed/claim_sentences.json"

# Ensure output directory exists
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

# Ensure NLTK data is downloaded
# Ensure NLTK data is downloaded
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)

KEYWORDS = [
    "side effect",
    "fertility",
    "infertility",
    "menstrual",
    "vaccine",
    "harm",
    "birth"
]

def clean_sentence(s):
    s = s.strip()
    s = re.sub(r"\s+", " ", s)
    return s

df = pd.read_json(INPUT_FILE, orient="records")

records = []

for _, row in df.iterrows():
    text = row["text"]
    sentences = nltk.sent_tokenize(text)

    for sent in sentences:
        sent_lower = sent.lower()

        if len(sent) < 20:
            continue

        if not any(k in sent_lower for k in KEYWORDS):
            continue

        records.append({
            "post_id": row["post_id"],
            "timestamp": row["timestamp"],
            "sentence": clean_sentence(sent)
        })

out_df = pd.DataFrame(records)
out_df.to_json(OUTPUT_FILE, orient="records", indent=4)

print(f"Extracted {len(out_df)} claim-like sentences")
