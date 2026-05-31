# -*- coding: utf-8 -*-
import sys, io, json, random
from datetime import datetime
from collections import Counter
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from utils.simulate import generate_users, simulate_interactions

# Load data
with open("final_items_20260528_184943.json", "r", encoding="utf-8") as f:
    chotot_items = json.load(f)
print(f"Chotot items: {len(chotot_items)}")

with open("fivegiay_items.json", "r", encoding="utf-8") as f:
    fivegiay_items = json.load(f)
print(f"5giay items: {len(fivegiay_items)}")

# Merge
all_items = chotot_items + fivegiay_items
print(f"Total raw items: {len(all_items)}")

# Clean: remove items missing critical fields
print("\n=== Cleaning ===")
before = len(all_items)
clean = []
for item in all_items:
    title = item.get("title")
    price = item.get("price")
    if not title or not price:
        continue
    clean.append(item)

print(f"Removed {before - len(clean)} items with missing title/price")
print(f"Clean items: {len(clean)}")

# Source breakdown
source_counts = Counter(item.get("source", "unknown") for item in clean)
print(f"By source: {dict(source_counts)}")

# Category breakdown
cat_counts = Counter(item.get("category", "unknown") for item in clean)
print(f"By category: {dict(cat_counts)}")

# Normalize category names (both sources use same slugs)
for item in clean:
    if item.get("category") not in [
        "laptop-cu", "dien-thoai-cu", "sach-giao-trinh",
        "ban-ghe-hoc-tap", "phu-kien", "do-gia-dung"
    ]:
        print(f"  WARN: unknown category '{item.get('category')}' in item: {item.get('title','')[:30]}")

# Balance per category
print("\n=== Balancing ===")
TARGETS = {
    "laptop-cu": 100,
    "dien-thoai-cu": 100,
    "sach-giao-trinh": 40,
    "ban-ghe-hoc-tap": 40,
    "phu-kien": 40,
    "do-gia-dung": 40,
}

balanced = []
for cat, target in TARGETS.items():
    cat_items = [item for item in clean if item.get("category") == cat]
    random.shuffle(cat_items)
    sampled = cat_items[:target]
    balanced.extend(sampled)
    print(f"  {cat}: {len(cat_items)} available, sampled {len(sampled)}")

random.shuffle(balanced)
print(f"Total balanced: {len(balanced)}")

# Source breakdown after balance
source_counts2 = Counter(item.get("source", "unknown") for item in balanced)
print(f"By source after balance: {dict(source_counts2)}")

# Simulate
print("\n=== Simulating ===")
users = generate_users(500)
interactions = simulate_interactions(balanced, users, 20, 100)
print(f"Users: {len(users)}, Interactions: {len(interactions)}")

# Export
output_items = f"final_items_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
output_full = output_items.replace("final_items", "final_full")

combined = {
    "generated_at": datetime.now().isoformat(),
    "total_items": len(balanced),
    "items": balanced,
    "users": users,
    "interactions": interactions,
}

with open(output_items, "w", encoding="utf-8") as f:
    json.dump(balanced, f, ensure_ascii=False, indent=2)
print(f"Items saved to: {output_items}")

with open(output_full, "w", encoding="utf-8") as f:
    json.dump(combined, f, ensure_ascii=False, indent=2)
print(f"Full data saved to: {output_full}")

# Stats
print("\n=== Final Stats ===")
cat_counts3 = Counter(item.get("category", "unknown") for item in balanced)
print("Category breakdown:")
for c, n in sorted(cat_counts3.items()):
    print(f"  {c}: {n}")

src_counts3 = Counter(item.get("source", "unknown") for item in balanced)
print("Source breakdown:")
for s, n in sorted(src_counts3.items()):
    print(f"  {s}: {n}")

# Interaction stats
interaction_types = Counter(i.get("event_type") for i in interactions)
print("Interaction types:")
for t, n in sorted(interaction_types.items()):
    print(f"  {t}: {n}")

print(f"\nPrice range:")
prices = [item.get("price", 0) or 0 for item in balanced]
prices = [p for p in prices if p > 0]
if prices:
    print(f"  Min: {min(prices):,}")
    print(f"  Max: {max(prices):,}")
    print(f"  Avg: {sum(prices)//len(prices):,}")
