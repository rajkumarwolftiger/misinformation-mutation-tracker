import requests
import pandas as pd
import time
import os

HEADERS = {"User-Agent": "misinfo-tracker/0.1"}

SUBREDDIT = "conspiracy"
SEARCH_KEYWORDS = [
    "covid vaccine",
    "mrna",
    "spike protein",
    "myocarditis",
    "clot",
    "pfizer",
    "moderna",
    "vaccine injury",
    "jab",
    "booster",
    "sudden death"
]
QUERY = " OR ".join([f'"{k}"' for k in SEARCH_KEYWORDS])

records = []
after = None

TARGET_POSTS = 1000
MAX_REQUESTS = 100  # Safety limit to prevent infinite loops
request_count = 0

print(f"Searching r/{SUBREDDIT} for: {QUERY}")

while len(records) < TARGET_POSTS and request_count < MAX_REQUESTS:
    url = f"https://www.reddit.com/r/{SUBREDDIT}/search.json"
    params = {
        "q": QUERY,
        "restrict_sr": 1,
        "limit": 100,
        "sort": "top",       # changed to top to get best all time
        "t": "year"            # past year
    }
    if after:
        params["after"] = after

    try:
        r = requests.get(url, headers=HEADERS, params=params)
        if r.status_code != 200:
            print(f"Error {r.status_code}: {r.text}")
            break
            
        data = r.json()
        posts = data["data"]["children"]
        
        if not posts:
            print("No more posts found.")
            break

        for post in posts:
            d = post["data"]
            # No manual text filtering needed as search handles it
            
            records.append({
                "post_id": d["id"],
                "text": d.get("title", "") + " " + d.get("selftext", ""),
                "timestamp": d["created_utc"],
                "subreddit": SUBREDDIT
            })
            
            if len(records) >= TARGET_POSTS:
                break

        after = data["data"]["after"]
        request_count += 1
        print(f"Collected {len(records)} posts so far...")
        
        if not after:
            print("Reached end of search results.")
            break
            
        time.sleep(1)

    except Exception as e:
        print(f"An error occurred: {e}")
        break


new_df = pd.DataFrame(records)
output_file = "data/raw/reddit_posts.json"

if os.path.exists(output_file):
    try:
        existing_df = pd.read_json(output_file, orient="records")
        final_df = pd.concat([existing_df, new_df], ignore_index=True)
        final_df.drop_duplicates(subset=["post_id"], keep="last", inplace=True)
        print(f"Merged {len(new_df)} new posts with {len(existing_df)} existing posts. Total: {len(final_df)}")
    except ValueError:
        print("Existing file could not be read. Overwriting.")
        final_df = new_df
else:
    final_df = new_df

final_df.to_json(output_file, orient="records")

print(f"Total posts saved: {len(final_df)}")
