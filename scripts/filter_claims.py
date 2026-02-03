import pandas as pd
import re

INPUT_FILE = "data/processed/claim_sentences.json"
OUTPUT_FILE = "data/processed/filtered_claims.json"

# Phrases that indicate weak or meta content
BLACKLIST_PHRASES = [
    "this subreddit",
    "mods removed",
    "reddit",
    "upvotes",
    "downvotes",
    "anyone else",
    "i think",
    "i feel",
    "just asking",
    "what do you think",
]

# Patterns that indicate an actual claim/assertion
CLAIM_PATTERNS = [
    r"cause[s]?",
    r"linked to",
    r"associated with",
    r"side effect",
    r"reported",
    r"increase[d]?",
    r"decrease[d]?",
    r"risk",
    r"harm",
    r"affect[s]?",
]

def is_valid_claim(sentence):
    s = sentence.lower()

    # Length filter
    if len(s.split()) < 6:
        return False

    # Blacklist filter
    for phrase in BLACKLIST_PHRASES:
        if phrase in s:
            return False

    # Must match at least one claim-like pattern
    if not any(re.search(p, s) for p in CLAIM_PATTERNS):
        return False

    return True


df = pd.read_json(INPUT_FILE, orient="records")

filtered = df[df["sentence"].apply(is_valid_claim)]

filtered.to_json(OUTPUT_FILE, orient="records", indent=4)

print(f"Before filtering: {len(df)} sentences")
print(f"After filtering:  {len(filtered)} sentences")
