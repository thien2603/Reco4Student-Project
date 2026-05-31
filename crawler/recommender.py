# -*- coding: utf-8 -*-
import sys, io, json, math
from datetime import datetime, timezone
from collections import defaultdict

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
from config import MONGO_URI, DB_NAME

CATEGORY_DESCRIPTIONS = {
    "laptop-cu": "laptop cũ, máy tính xách tay đã qua sử dụng",
    "dien-thoai-cu": "điện thoại cũ, smartphone đã qua sử dụng",
    "sach-giao-trinh": "sách giáo trình, sách học tập",
    "ban-ghe-hoc-tap": "bàn ghế học tập, bàn làm việc",
    "phu-kien": "phụ kiện điện tử, phụ kiện máy tính",
    "do-gia-dung": "đồ gia dụng, đồ dùng gia đình",
}

EVENT_WEIGHTS = {"view": 1, "click": 2, "save": 3, "chat": 4, "purchase": 5}


def build_user_embedding(model, user, interactions, url_to_item):
    embeds = []
    cats = user.get("preferred_categories", [])
    if cats:
        texts = [CATEGORY_DESCRIPTIONS.get(c, c) for c in cats]
        cat_emb = model.encode(texts, normalize_embeddings=True)
        embeds.extend(cat_emb.tolist())

    uid = user["user_id"]
    for iao in interactions:
        if iao["user_id"] != uid:
            continue
        item = url_to_item.get(iao["item_url"])
        if item and item.get("embedding"):
            w = EVENT_WEIGHTS.get(iao["event_type"], 1)
            embeds.extend([item["embedding"]] * w)

    if not embeds:
        return None

    avg = [sum(vals) / len(vals) for vals in zip(*embeds)]
    norm = math.sqrt(sum(v * v for v in avg))
    if norm == 0:
        return None
    return [v / norm for v in avg]


def semantic_pipeline(db, user_emb, top_k=50):
    pipeline = [
        {
            "$vectorSearch": {
                "index": "items_embedding_index",
                "path": "embedding",
                "queryVector": user_emb,
                "numCandidates": top_k * 2,
                "limit": top_k,
            }
        },
        {"$addFields": {"semanticScore": {"$meta": "vectorSearchScore"}}},
        {"$project": {"item_id": 1, "title": 1, "price": 1, "url": 1,
                      "location": 1, "date_posted": 1, "category": 1,
                      "source": 1, "semanticScore": 1}},
    ]
    return list(db["items"].aggregate(pipeline))


def collaborative_pipeline(db, user_id, user_item_urls, url_to_item, top_k=50):
    if not user_item_urls:
        return []

    # Find similar users who interacted with same item_urls
    similar_pipe = [
        {"$match": {"item_url": {"$in": list(user_item_urls)},
                    "user_id": {"$ne": user_id}}},
        {"$group": {"_id": "$user_id", "overlap": {"$sum": 1}}},
        {"$sort": {"overlap": -1}},
        {"$limit": 50},
    ]
    similar = list(db["interactions"].aggregate(similar_pipe))
    similar_ids = [s["_id"] for s in similar]
    if not similar_ids:
        return []

    user_weight = {s["_id"]: s["overlap"] for s in similar}

    collab_pipe = [
        {"$match": {"user_id": {"$in": similar_ids},
                    "item_url": {"$nin": list(user_item_urls)}}},
        {"$group": {
            "_id": "$item_url",
            "score": {"$sum": {"$multiply": [
                {"$let": {
                    "vars": {"uw": {"$literal": user_weight}},
                    "in": {"$ifNull": [{"$getField": {
                        "field": {"$toString": "$user_id"},
                        "input": {"$objectToArray": {"$literal": user_weight}}
                    }}, 1]}
                }},
                {"$switch": {
                    "branches": [
                        {"case": {"$eq": ["$event_type", "purchase"]}, "then": 5},
                        {"case": {"$eq": ["$event_type", "chat"]},    "then": 4},
                        {"case": {"$eq": ["$event_type", "save"]},    "then": 3},
                        {"case": {"$eq": ["$event_type", "click"]},   "then": 2},
                    ], "default": 1
                }}
            ]}}
        }},
        {"$sort": {"score": -1}},
        {"$limit": top_k},
    ]
    results = list(db["interactions"].aggregate(collab_pipe))
    if not results:
        return []

    out = []
    for r in results:
        item = url_to_item.get(r["_id"])
        if item:
            out.append({
                "item_id": item["item_id"],
                "title": item.get("title", ""),
                "price": item.get("price", ""),
                "url": item.get("url", ""),
                "location": item.get("location", ""),
                "date_posted": item.get("date_posted", ""),
                "category": item.get("category", ""),
                "source": item.get("source", ""),
                "collaborativeScore": min(r["score"] / 100.0, 1.0),
            })
    return out


# ── Reranker ─────────────────────────────────────────────────────
def parse_price(val):
    if val is None:
        return None
    if isinstance(val, (int, float)):
        return float(val)
    s = str(val).replace(" ", "").replace(",", "").replace(".", "")
    import re
    nums = re.findall(r'\d+', s)
    return float(nums[0]) if nums else None


def freshness_score(date_str):
    if not date_str:
        return 0.5
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%Y-%m-%dT%H:%M:%S.%f"):
        try:
            dt = datetime.strptime(date_str, fmt).replace(tzinfo=timezone.utc)
            break
        except ValueError:
            continue
    else:
        return 0.5
    now = datetime.now(timezone.utc)
    days = (now - dt).days
    return max(0, min(1, 1 - days / 365.0))


def price_fit_score(price_val, avg, std):
    if price_val is None or avg is None or std is None or std < 1:
        return 0.5
    z = abs(price_val - avg) / std
    return max(0, min(1, 1 - z / 3.0))


def rerank(semantic_items, collab_items, user_interactions, top_n=10):
    seen = set()
    candidates = []

    for item in semantic_items:
        iid = item["item_id"]
        if iid in seen:
            continue
        seen.add(iid)
        candidates.append({**item, "semanticScore": item.get("semanticScore", 0), "collaborativeScore": 0})

    for item in collab_items:
        iid = item["item_id"]
        if iid in seen:
            for c in candidates:
                if c["item_id"] == iid:
                    c["collaborativeScore"] = item.get("collaborativeScore", 0)
                    break
            continue
        seen.add(iid)
        candidates.append({**item, "semanticScore": 0, "collaborativeScore": item.get("collaborativeScore", 0)})

    if not candidates:
        return []

    price_vals = []
    for iao in user_interactions:
        p = iao.get("price")
        pn = parse_price(p) if isinstance(p, str) else (float(p) if isinstance(p, (int, float)) else None)
        if pn and pn > 0:
            price_vals.append(pn)
    avg_p = sum(price_vals) / len(price_vals) if price_vals else None
    std_p = (sum((v - avg_p) ** 2 for v in price_vals) / len(price_vals)) ** 0.5 if len(price_vals) > 1 else None

    for item in candidates:
        sem = item.get("semanticScore", 0)
        col = item.get("collaborativeScore", 0)
        fresh = freshness_score(item.get("date_posted"))
        price_val = parse_price(item.get("price"))
        pfit = price_fit_score(price_val, avg_p, std_p)
        score = 0.40 * sem + 0.30 * col + 0.15 * fresh + 0.10 * pfit
        item["freshnessScore"] = round(fresh, 4)
        item["priceFitScore"] = round(pfit, 4)
        item["final_score"] = round(score, 4)

    candidates.sort(key=lambda x: x["final_score"], reverse=True)

    selected = []
    cat_count = defaultdict(int)
    remaining = list(candidates)

    while remaining and len(selected) < top_n:
        best = None
        for i, item in enumerate(remaining):
            cat = item.get("category", "other")
            div_bonus = 0.05 * (1 - cat_count.get(cat, 0) / max(len(selected), 1))
            adj = item["final_score"] + div_bonus
            if best is None or adj > best["score"]:
                best = {"item": item, "idx": i, "score": adj, "bonus": div_bonus}
        if best:
            best["item"]["diversityBonus"] = round(best["bonus"], 4)
            selected.append(best["item"])
            cat_count[best["item"].get("category", "other")] += 1
            remaining.pop(best["idx"])

    results = []
    for item in selected:
        reasons = []
        if item.get("semanticScore", 0) > 0.5:
            reasons.append("Phù hợp với sở thích của bạn")
        if item.get("collaborativeScore", 0) > 0.3:
            reasons.append("Người dùng tương tự cũng quan tâm")
        if item.get("freshnessScore", 0) > 0.8:
            reasons.append("Tin mới đăng")
        if item.get("priceFitScore", 0) > 0.7:
            reasons.append("Giá phù hợp với bạn")
        if item.get("diversityBonus", 0) > 0.02:
            reasons.append("Đa dạng danh mục")
        if not reasons:
            reasons.append("Gợi ý cho bạn")

        results.append({
            "rank": len(results) + 1,
            "item_id": item["item_id"],
            "title": item.get("title", ""),
            "price": item.get("price", ""),
            "url": item.get("url", ""),
            "category": item.get("category", ""),
            "source": item.get("source", ""),
            "final_score": item["final_score"],
            "reasons": reasons,
        })
    return results


# ── Main ──────────────────────────────────────────────────────────
def main(user_id=None):
    model = SentenceTransformer("all-MiniLM-L6-v2")
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=10000)
    db = client[DB_NAME]

    if user_id:
        user = db["users"].find_one({"user_id": user_id})
        if not user:
            print("User %s not found" % user_id)
            return
    else:
        user = list(db["users"].aggregate([{"$sample": {"size": 1}}]))[0]
    uid = user["user_id"]
    print("=== User: %s (preferred: %s) ===" % (uid, user.get("preferred_categories", [])))

    interactions = list(db["interactions"].find({}))
    items = list(db["items"].find({"embedding": {"$exists": True, "$ne": []}}, {}))

    # Build url → item mapping
    url_to_item = {}
    for it in items:
        if it.get("url") and it.get("embedding"):
            url_to_item[it["url"]] = it
    print("Interactions: %d, Items with embedding: %d, URL mappings: %d" % (
        len(interactions), len(items), len(url_to_item)))

    # Build user embedding
    user_emb = build_user_embedding(model, user, interactions, url_to_item)
    if user_emb is None:
        cats = user.get("preferred_categories", [])
        if cats:
            texts = [CATEGORY_DESCRIPTIONS.get(c, c) for c in cats]
            cat_emb = model.encode(texts, normalize_embeddings=True)
            user_emb = cat_emb.mean(axis=0).tolist()
    print("User embedding built" + (" (from history + categories)" if user_emb else " (fallback)"))

    if not user_emb:
        print("Could not build user embedding!")
        return

    # Semantic
    print("\n--- Semantic $vectorSearch ---")
    semantic_items = semantic_pipeline(db, user_emb, top_k=50)
    print("Found %d items (semantic)" % len(semantic_items))
    for it in semantic_items[:3]:
        print("  %s | %.4f | %s" % (it["item_id"], it["semanticScore"], it["title"][:60]))

    # Collaborative
    user_item_urls = {iao["item_url"] for iao in interactions if iao["user_id"] == uid}
    print("\n--- Collaborative Filtering (user has %d interactions, %d unique items) ---" % (
        sum(1 for iao in interactions if iao["user_id"] == uid), len(user_item_urls)))
    collab_items = collaborative_pipeline(db, uid, user_item_urls, url_to_item, top_k=50)
    print("Found %d items (collaborative)" % len(collab_items))
    for it in collab_items[:3]:
        print("  %s | %.4f | %s" % (it["item_id"], it.get("collaborativeScore", 0), it["title"][:60]))

    # Rerank
    print("\n--- Reranking ---")
    user_interactions_list = [iao for iao in interactions if iao["user_id"] == uid]
    results = rerank(semantic_items, collab_items, user_interactions_list, top_n=10)
    results.sort(key=lambda x: x["rank"])

    if not results:
        print("No recommendations generated!")
        return

    print("\n=== Top-%d Recommendations ===" % len(results))
    print("%-4s %-20s %-12s %-12s %-7s %s" % ("#", "Item ID", "Price", "Category", "Score", "Reasons"))
    print("-" * 100)
    for r in results:
        print("%-4d %-20s %-12s %-12s %-7.4f %s" % (
            r["rank"], r["item_id"], r["price"], r["category"],
            r["final_score"], "; ".join(r["reasons"])))

    log_entry = {
        "user_id": uid,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "top_n": len(results),
        "recommendations": results,
        "pipeline_summary": {
            "semantic_candidates": len(semantic_items),
            "collaborative_candidates": len(collab_items),
            "final_reranked": len(results),
        }
    }
    db["recommendation_logs"].insert_one(log_entry)
    print("\nSaved to recommendation_logs")
    client.close()
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", help="user_id (e.g., USER_001)")
    args = parser.parse_args()
    main(args.user)
