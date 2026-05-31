# -*- coding: utf-8 -*-
from pymongo import MongoClient
from config import MONGO_URI, DB_NAME
from sentence_transformers import SentenceTransformer

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
model = SentenceTransformer("all-MiniLM-L6-v2")

query = "Tôi là sinh viên CNTT tìm laptop"
query_emb = model.encode(query, normalize_embeddings=True).tolist()

pipe = [
    {"$vectorSearch": {
        "index": "items_embedding_index", "path": "embedding",
        "queryVector": query_emb, "numCandidates": 200, "limit": 100,
    }},
    {"$addFields": {"semanticScore": {"$meta": "vectorSearchScore"}}},
    {"$project": {"_id": 0, "embedding": 0}},
]
items = list(db["items"].aggregate(pipe))
print(f"Vector search returned: {len(items)} items")

lap = [it for it in items if it.get("category") == "laptop-cu"]
print(f"After laptop-cu filter: {len(lap)} items")

loc_filtered = [it for it in lap if "quận 8" in (it.get("location") or "").lower()]
print(f"After quận 8 filter: {len(loc_filtered)} items")
for it in loc_filtered:
    print(f"  {it['item_id']} | {it.get('title','')[:50]} | {it.get('price')} | {it.get('location','')}")

# Check what locations exist in laptop-cu items
all_locs = set()
for it in lap:
    loc = it.get("location", "") or ""
    all_locs.add(loc)
print(f"\nAll laptop-cu locations in results ({len(all_locs)} unique):")
for loc in sorted(all_locs):
    matching = "quận 8" in loc.lower()
    print(f"  {'✓' if matching else ' '} {loc}")

client.close()
