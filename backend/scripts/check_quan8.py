# -*- coding: utf-8 -*-
from pymongo import MongoClient
from config import MONGO_URI, DB_NAME
import re

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

items = list(db["items"].find(
    {"location": re.compile(r"qu.n\s*8", re.IGNORECASE)},
    {"_id": 0, "embedding": 0}
))
print(f"Items with Quận 8 in location: {len(items)}")
for it in items:
    print(f"  {it.get('item_id','')} | {str(it.get('title',''))[:60]} | {it.get('price','')} | {it.get('category','')} | {it.get('location','')}")

client.close()
