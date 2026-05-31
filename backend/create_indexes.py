# -*- coding: utf-8 -*-
"""
Run once to create MongoDB indexes for performance.
Usage:  python create_indexes.py
"""
from pymongo import MongoClient
from config import MONGO_URI, DB_NAME

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

collections = {
    "interactions": [
        ("user_id_idx", {"user_id": 1}),
        ("item_url_idx", {"item_url": 1}),
        ("user_event_idx", {"user_id": 1, "event_type": 1}),
    ],
    "items": [
        ("category_idx", {"category": 1}),
        ("crawled_at_idx", {"crawled_at": -1}),
        ("url_idx", [("url", 1)], {"unique": True}),
        ("embedding_idx", {"embedding": 1}, {"sparse": True}),
        ("title_text_desc_text_idx", {"title": "text", "description": "text"}),
        ("cat_price_idx", {"category": 1, "price": 1}),
        ("cat_location_idx", {"category": 1, "location": 1}),
    ],
    "recommendation_logs": [
        ("user_rec_idx", {"user_id": 1}),
    ],
    "feedback_logs": [
        ("user_fb_idx", {"user_id": 1}),
    ],
}

for coll_name, indexes in collections.items():
    coll = db[coll_name]
    for spec in indexes:
        name = spec[0]
        keys = spec[1]
        kwargs = spec[2] if len(spec) > 2 else {}
        try:
            coll.create_index(keys, name=name, **kwargs)
            print(f"  OK  {coll_name}.{name}")
        except Exception as e:
            print(f"FAIL  {coll_name}.{name}: {e}")

print("Done. Remember to also create the Atlas Search index 'items_embedding_index' "
      "on items.embedding (cosine) via the Atlas UI if not already present.")
client.close()
