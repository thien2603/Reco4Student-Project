# -*- coding: utf-8 -*-
import sys, io, json, hashlib
from datetime import datetime
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from pymongo import MongoClient
from config import MONGO_URI, DB_NAME

client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
db = client[DB_NAME]

# Load data
with open("final_full_20260529_023042.json", "r", encoding="utf-8") as f:
    full = json.load(f)

raw_items = full["items"]
raw_users = full["users"]
raw_interactions = full["interactions"]

# ---------------------------------------------------------------------------
# 1. Build items with item_id, text, embedding
# ---------------------------------------------------------------------------
source_counter = {}
items = []
for item in raw_items:
    src = item.get("source", "unknown").upper()
    source_counter[src] = source_counter.get(src, 0) + 1
    item_id = "%s_%03d" % (src, source_counter[src])

    # Build searchable text field
    text_parts = [
        item.get("title", ""),
        item.get("description", ""),
        item.get("category", ""),
        "condition:" + item.get("condition", "") if item.get("condition") else "",
        "location:" + item.get("location", "") if item.get("location") else "",
        "price:%d" % item.get("price", 0) if item.get("price") else "",
    ]
    text = " | ".join(p for p in text_parts if p)

    items.append({
        "item_id": item_id,
        "title": item.get("title"),
        "price": item.get("price"),
        "url": item.get("url"),
        "location": item.get("location"),
        "date_posted": item.get("date_posted"),
        "description": item.get("description"),
        "images": item.get("images", []),
        "condition": item.get("condition"),
        "category": item.get("category"),
        "source": item.get("source"),
        "crawled_at": item.get("crawled_at"),
        "text": text,
        "embedding": [],
    })

# Build item_id lookup by url
url_to_item_id = {item["url"]: item["item_id"] for item in items}

# ---------------------------------------------------------------------------
# 2. Users with preferred_categories
# ---------------------------------------------------------------------------
users = raw_users  # simulate.py already adds preferred_categories

# ---------------------------------------------------------------------------
# 3. Interactions with item_id
# ---------------------------------------------------------------------------
interactions = []
for inter in raw_interactions:
    iid = url_to_item_id.get(inter.get("item_url"))
    if not iid:
        continue
    interactions.append({
        "user_id": inter["user_id"],
        "item_id": iid,
        "item_url": inter.get("item_url"),
        "event_type": inter["event_type"],
        "category": inter.get("category"),
        "price": inter.get("price"),
        "timestamp": inter.get("timestamp"),
    })

# ---------------------------------------------------------------------------
# 4. recommendation_logs (empty, ready for future use)
# ---------------------------------------------------------------------------
recommendation_logs = []

# ---------------------------------------------------------------------------
# Push to MongoDB
# ---------------------------------------------------------------------------
db["items"].drop()
db["users"].drop()
db["interactions"].drop()
db["recommendation_logs"].drop()

db["items"].insert_many(items)
db["users"].insert_many(users)
db["interactions"].insert_many(interactions)
if recommendation_logs:
    db["recommendation_logs"].insert_many(recommendation_logs)

print("=" * 60)
print("  Pushed to MongoDB Atlas - database: %s" % DB_NAME)
print("=" * 60)
for col_name in ["items", "users", "interactions", "recommendation_logs"]:
    count = db[col_name].count_documents({})
    print("  %s: %d documents" % (col_name, count))

print()
print("  Sample item_id mapping:")
for item in items[:3]:
    print("    %s -> %s" % (item["item_id"], item["title"][:40]))

print()
print("  Text field sample:")
print("    ", items[0].get("text", "")[:150])

client.close()
print("Done!")
