# -*- coding: utf-8 -*-
"""
Clean, balance, and finalize dataset before vector search + aggregation.
"""
import sys, io, json, random
from datetime import datetime
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

random.seed(42)

# ── 1. LOAD ──────────────────────────────────────────────────
with open("crawled_data_20260528_171112.json", encoding="utf-8") as f:
    items = json.load(f)

print(f"Loaded: {len(items)} items")

# ── 2. CLEAN ──────────────────────────────────────────────────
REQUIRED = {"title", "price", "url", "category", "source"}
before = len(items)

items = [it for it in items if all(k in it and it[k] is not None for k in REQUIRED)]

# Also drop items where title or description is too short/spammy
items = [it for it in items
         if len(it.get("title", "")) > 5
         and (it.get("description") is None or len(it["description"]) > 10)]

print(f"After clean (missing fields, short text): {len(items)} (removed {before - len(items)})")

# ── 3. BALANCE CATEGORIES ─────────────────────────────────────
TARGETS = {
    "laptop-cu":       100,
    "dien-thoai-cu":   100,
    "sach-giao-trinh":  60,
    "ban-ghe-hoc-tap":  60,
    "phu-kien":         50,
    "do-gia-dung":      50,
}

balanced = {}
for cat, target in TARGETS.items():
    pool = [it for it in items if it["category"] == cat]
    if len(pool) > target:
        pool = random.sample(pool, target)
    balanced[cat] = pool

items_balanced = []
for cat_list in balanced.values():
    items_balanced.extend(cat_list)

random.shuffle(items_balanced)
print(f"After balancing: {len(items_balanced)} items")
for cat, lst in sorted(balanced.items()):
    print(f"  {cat}: {len(lst)}")

# ── 4. UPDATE SIMULATION (category-aware) ─────────────────────
FIRST_NAMES = ["Anh","Binh","Chau","Dung","Giang","Ha","Hieu","Hoa","Hung",
               "Khanh","Lan","Linh","Mai","Minh","Nam","Ngoc","Phong","Phuong",
               "Quan","Quynh","Son","Tam","Thanh","Thao","Thien","Trang","Tuan","Van",
               "Viet","Vy","An","Bao","Cuong","Duong","Hien","Hoang","Huong"]
LAST_NAMES = ["Nguyen","Tran","Le","Pham","Hoang","Huynh","Vu","Phan","Vo","Dang",
              "Bui","Do","Ngo","Duong","Ly","Dinh","Truong","Thai","Mai","Chau"]
CITIES = ["Hồ Chí Minh","Hà Nội","Đà Nẵng","Hải Phòng","Cần Thơ",
          "Biên Hòa","Đà Lạt","Nha Trang","Huế","Vũng Tàu"]
EVENTS = ["view","click","save","chat","purchase"]
WEIGHTS = [0.50, 0.20, 0.15, 0.10, 0.05]

def generate_users(count=500):
    users = []
    for i in range(count):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        cats = random.sample(list(TARGETS.keys()), random.randint(1, 2))
        users.append({
            "user_id": f"U{i+1:05d}",
            "name": f"{last} {first}",
            "age": random.randint(18, 55),
            "city": random.choice(CITIES),
            "preferred_categories": cats,
            "created_at": (datetime.now().replace(microsecond=0).isoformat()),
        })
    return users

def simulate_interactions(items, users, min_n=20, max_n=100):
    interactions = []
    cat_index = {}
    for it in items:
        cat_index.setdefault(it.get("category"), []).append(it)

    for user in users:
        n = random.randint(min_n, max_n)
        # 70% from preferred categories, 30% from others
        preferred = []
        other = []
        for it in items:
            if it["category"] in user["preferred_categories"]:
                preferred.append(it)
            else:
                other.append(it)

        k_pref = min(int(n * 0.7), len(preferred))
        k_other = min(n - k_pref, len(other))
        sampled = random.sample(preferred, k_pref) + random.sample(other, k_other)
        random.shuffle(sampled)

        for item in sampled[:n]:
            event = random.choices(EVENTS, weights=WEIGHTS, k=1)[0]
            interactions.append({
                "user_id": user["user_id"],
                "item_url": item["url"],
                "event_type": event,
                "category": item.get("category"),
                "price": item.get("price"),
                "timestamp": (
                    datetime.now().replace(microsecond=0).isoformat()
                ),
            })
    return interactions

users = generate_users(500)
interactions = simulate_interactions(items_balanced, users, 20, 100)

# ── 5. EXPORT ─────────────────────────────────────────────────
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# Items only
items_path = f"final_items_{timestamp}.json"
with open(items_path, "w", encoding="utf-8") as f:
    json.dump(items_balanced, f, ensure_ascii=False, indent=2)

# Full dataset
full = {
    "generated_at": datetime.now().isoformat(),
    "total_items": len(items_balanced),
    "total_users": len(users),
    "total_interactions": len(interactions),
    "items": items_balanced,
    "users": users,
    "interactions": interactions,
}
full_path = f"final_full_{timestamp}.json"
with open(full_path, "w", encoding="utf-8") as f:
    json.dump(full, f, ensure_ascii=False, indent=2)

# ── 6. FINAL DISTRIBUTION REPORT ──────────────────────────────
event_dist = Counter(i["event_type"] for i in interactions)
history = Counter()
for u in users:
    n = sum(1 for i in interactions if i["user_id"] == u["user_id"])
    history[n] += 1

cat_dist = Counter(it["category"] for it in items_balanced)
item_user = Counter(i["item_url"] for i in interactions)

print()
print("=" * 55)
print("  FINAL DATASET REPORT")
print("=" * 55)
print(f"  Items:       {len(items_balanced)}")
print(f"  Users:       {len(users)}")
print(f"  Interactions:{len(interactions)}")
print()
print("  Category distribution:")
for c, n in sorted(cat_dist.items()):
    bar = "█" * max(1, n // 5)
    print(f"    {c:<20} {n:>4}  {bar}")
print()
print("  Event distribution:")
for ev in EVENTS:
    c = event_dist.get(ev, 0)
    bar = "█" * max(1, c // 300)
    print(f"    {ev:<12} {c:>6} ({c/len(interactions)*100:5.1f}%)  {bar}")
print()
print("  User history length:")
buckets = {"20-39": 0, "40-59": 0, "60-79": 0, "80-100": 0}
for n, count in history.items():
    if n < 40: buckets["20-39"] += count
    elif n < 60: buckets["40-59"] += count
    elif n < 80: buckets["60-79"] += count
    else: buckets["80-100"] += count
for b, count in buckets.items():
    bar = "█" * (count // 6)
    print(f"    {b:<10} {count:>4} user  {bar}")
print()
print(f"  Item coverage: {len(item_user)}/{len(items_balanced)} ({len(item_user)/len(items_balanced)*100:.0f}%)")
print(f"  Avg users/item: {sum(item_user.values())/len(item_user):.1f}")
print()
print("  Files:")
print(f"    {items_path}")
print(f"    {full_path}")
