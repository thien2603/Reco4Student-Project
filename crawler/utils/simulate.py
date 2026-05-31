import random
import json
from datetime import datetime, timedelta


ALL_CATEGORIES = [
    "laptop-cu", "dien-thoai-cu", "sach-giao-trinh",
    "ban-ghe-hoc-tap", "phu-kien", "do-gia-dung",
]


def generate_users(count=500, categories=None):
    first_names = ["Anh", "Binh", "Chau", "Dung", "Em", "Giang", "Ha", "Hieu", "Hoa", "Hung",
                   "Khanh", "Lan", "Linh", "Mai", "Minh", "Nam", "Ngoc", "Oanh", "Phong", "Phuong",
                   "Quan", "Quynh", "Son", "Tam", "Thanh", "Thao", "Thien", "Trang", "Tuan", "Van",
                   "Viet", "Vy", "An", "Bao", "Cuong", "Duong", "Ha", "Hien", "Hoang", "Huong"]
    last_names = ["Nguyen", "Tran", "Le", "Pham", "Hoang", "Huynh", "Vu", "Phan", "Vo", "Dang",
                  "Bui", "Do", "Ngo", "Duong", "Ly", "Dinh", "Truong", "Thai", "Mai", "Chau"]
    if categories is None:
        categories = ALL_CATEGORIES

    users = []
    for i in range(count):
        first = random.choice(first_names)
        last = random.choice(last_names)
        n_pref = random.randint(1, 2)
        preferred = random.sample(categories, min(n_pref, len(categories)))
        users.append({
            "user_id": f"U{i+1:05d}",
            "name": f"{last} {first}",
            "age": random.randint(18, 55),
            "city": random.choice(["Hồ Chí Minh", "Hà Nội", "Đà Nẵng", "Hải Phòng", "Cần Thơ",
                                   "Biên Hòa", "Đà Lạt", "Nha Trang", "Huế", "Vũng Tàu"]),
            "preferred_categories": preferred,
            "created_at": (datetime.now() - timedelta(days=random.randint(30, 730))).isoformat(),
        })
    return users


def simulate_interactions(items, users, min_per_user=20, max_per_user=100):
    events = ["view", "click", "save", "chat", "purchase"]
    weights = [0.5, 0.2, 0.15, 0.1, 0.05]

    interactions = []
    for user in users:
        n = random.randint(min_per_user, max_per_user)
        sampled_items = random.sample(items, min(n, len(items)))
        preferred = set(user.get("preferred_categories", []))

        for item in sampled_items:
            event_type = random.choices(events, weights=weights, k=1)[0]
            # 70% interactions from preferred categories
            if preferred and item.get("category") not in preferred and random.random() < 0.7:
                continue
            interactions.append({
                "user_id": user["user_id"],
                "item_id": item.get("item_id"),
                "item_url": item["url"],
                "event_type": event_type,
                "category": item.get("category", "unknown"),
                "price": item.get("price"),
                "timestamp": (datetime.now() - timedelta(
                    days=random.randint(0, 30),
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59)
                )).isoformat(),
            })
    return interactions


if __name__ == "__main__":
    import sys, os
    sys.stdout = open(sys.stdout.fileno(), mode='w', encoding='utf-8', buffering=1)

    items_path = sys.argv[1] if len(sys.argv) > 1 else None
    if items_path and os.path.exists(items_path):
        with open(items_path, "r", encoding="utf-8") as f:
            items = json.load(f)
    else:
        print("Usage: python utils/simulate.py <items_json_path>")
        sys.exit(1)

    print(f"Loaded {len(items)} items")

    users = generate_users(500)
    print(f"Generated {len(users)} users")

    interactions = simulate_interactions(items, users, 20, 100)
    print(f"Generated {len(interactions)} interactions")

    output = {
        "generated_at": datetime.now().isoformat(),
        "users": users,
        "interactions": interactions,
    }

    out_path = f"simulated_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    print(f"Saved to {out_path}")

    print("\nSample user:", json.dumps(users[0], ensure_ascii=False))
    print("Sample interaction:", json.dumps(interactions[0], ensure_ascii=False))
