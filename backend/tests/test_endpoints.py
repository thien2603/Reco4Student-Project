# -*- coding: utf-8 -*-
import urllib.request, json

base = "http://localhost:8006"

# 1. Health
r = urllib.request.urlopen(base + "/health")
d = json.loads(r.read())
print(f"1. /health: {d['status']}")

# 2. Chat
body = json.dumps({"query": "toi can laptop 8 trieu", "user_id": "U00001"}).encode("utf-8")
req = urllib.request.Request(base + "/chat", data=body, headers={"Content-Type": "application/json"})
try:
    d = json.loads(urllib.request.urlopen(req).read())
except urllib.error.HTTPError as e:
    print(f"2. /chat FAILED: {e.code} {e.read().decode('utf-8')}")
    exit(1)
cat = d["parsed"].get("category")
budget = d["parsed"].get("budget")
n = len(d.get("results", []))
print(f"2. /chat: cat={cat} budget={budget} results={n}")

# 3. Hybrid search
r = urllib.request.urlopen(base + "/hybrid-search?query=laptop+8+trieu&top_n=5")
d = json.loads(r.read())
hybrid_scores = all("hybrid_score" in it for it in d.get("results", []))
print(f"3. /hybrid-search: total={d.get('total')} hybrid_scores={hybrid_scores}")

# 4. Recommend
r = urllib.request.urlopen(base + "/recommend/U00001?top_n=5")
d = json.loads(r.read())
print(f"4. /recommend: user={d.get('user_id')} recs={len(d.get('recommendations', []))}")

# 5. Item
r = urllib.request.urlopen(base + "/item/CHOTOT_001")
d = json.loads(r.read())
print(f"5. /item: title={d.get('title', '')[:40]}")

# 6. Dashboard
r = urllib.request.urlopen(base + "/dashboard/stats")
d = json.loads(r.read())
print(f"6. /dashboard: items={d.get('total_items')} users={d.get('total_users')} cats={len(d.get('top_categories', []))}")

print("\nALL OK")
