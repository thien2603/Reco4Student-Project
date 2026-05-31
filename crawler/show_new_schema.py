# -*- coding: utf-8 -*-
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# === users ===
user_sample = {
    "user_id": "U00001",
    "name": "Nguyen Van A",
    "age": 28,
    "city": "Ho Chi Minh",
    "preferred_categories": ["laptop-cu", "phu-kien"],
    "created_at": "2025-01-15T08:30:00.000000"
}

# === items ===
item_sample = {
    "item_id": "CHOTOT_001",
    "title": "Macbook Pro M3 16GB 512GB",
    "price": 28000000,
    "url": "https://www.chotot.com/...",
    "location": "TP. Hồ Chí Minh",
    "date_posted": "2025-05-28",
    "description": "Máy mới 99%, còn bảo hành...",
    "images": ["https://cdn.chotot.com/..."],
    "condition": "Đã sử dụng (chưa sửa chữa)",
    "category": "laptop-cu",
    "source": "chotot",
    "crawled_at": "2025-05-29T10:00:00.000000",
    "text": "Macbook Pro M3 16GB 512GB Máy mới 99%, còn bảo hành... laptop-cu chotot TP. Hồ Chí Minh 28000000",
    "embedding": [0.0123, -0.0456, 0.0789, ...]  # vector 384/768 dims
}

# === interactions ===
interaction_sample = {
    "user_id": "U00001",
    "item_id": "CHOTOT_001",
    "event_type": "view",           # view | click | save | chat | purchase
    "category": "laptop-cu",
    "price": 28000000,
    "timestamp": "2025-05-29T10:30:00.000000"
}

# === recommendation_logs ===
rec_log_sample = {
    "user_id": "U00001",
    "requested_at": "2025-05-29T10:30:00.000000",
    "strategy": "hybrid",            # content_based | collaborative | hybrid | popular
    "results": [
        {"item_id": "CHOTOT_005", "score": 0.95, "rank": 1},
        {"item_id": "5GIAY_012",  "score": 0.87, "rank": 2},
        {"item_id": "CHOTOT_018", "score": 0.76, "rank": 3},
    ],
    "user_preferences": ["laptop-cu", "phu-kien"],
    "response_time_ms": 245
}

print("=" * 60)
print("1. users")
print("=" * 60)
print(json.dumps(user_sample, ensure_ascii=False, indent=2))
print()

print("=" * 60)
print("2. items")
print("=" * 60)
print(json.dumps({k: v if k != "embedding" else "[0.0123, -0.0456, ... 384 dims]" for k, v in item_sample.items()}, ensure_ascii=False, indent=2))
print()

print("=" * 60)
print("3. interactions")
print("=" * 60)
print(json.dumps(interaction_sample, ensure_ascii=False, indent=2))
print()

print("=" * 60)
print("4. recommendation_logs")
print("=" * 60)
print(json.dumps(rec_log_sample, ensure_ascii=False, indent=2))
