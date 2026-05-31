# -*- coding: utf-8 -*-
import sys, io, json, math, random, re, unicodedata, hashlib
from datetime import datetime, timezone
from collections import defaultdict
from typing import Optional


def normalize_vn(text):
    """Strip Vietnamese diacritics for keyword matching."""
    text = unicodedata.normalize('NFD', text.lower())
    chars = [c for c in text if unicodedata.category(c) != 'Mn']
    out = []
    for c in chars:
        if c == 'đ':
            out.append('d')
        else:
            out.append(c)
    return ''.join(out)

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

# Scoring weights — extracted as constants for easy tuning
W_SEM_DEFAULT = 0.50
W_FRESH_DEFAULT = 0.20
W_PFIT_DEFAULT = 0.15
W_COL_DEFAULT = 0.30
W_FRESH_RERANK = 0.15
W_PFIT_RERANK = 0.10
# Deal-score composition (0–100)
DS_SEM = 0.35
DS_COL = 0.25
DS_FRESH = 0.20
DS_PFIT = 0.20


class RecommenderService:
    def __init__(self):
        self._model = None
        self._client = None
        self._db = None
        self._index_checked = False

    def _ensure_vector_index(self):
        """Check if vector search index exists. Warn if missing."""
        if self._index_checked:
            return
        try:
            # Check Atlas Search indexes (includes vector search index)
            has_vector = False
            for idx in self.db["items"].list_search_indexes():
                if idx.get("name") == "items_embedding_index":
                    has_vector = True
                    break
            if not has_vector:
                print("WARNING: Atlas Search index 'items_embedding_index' not found. "
                      "Create it from Atlas UI: items.embedding (cosine, dims=384).")
        except AttributeError:
            # PyMongo < 4.5 doesn't support list_search_indexes; skip check
            pass
        except Exception as e:
            print(f"WARNING: Cannot verify Atlas Search indexes: {e}")

        try:
            # Check regular MongoDB indexes (text, compound, etc.)
            indexes = self.db["items"].index_information()
            has_text = any(
                "text" in str(idx.get("key", {})) for idx in indexes.values()
            )
            if not has_text:
                print("NOTE: No text index found on items. "
                      "hybrid_search() will fall back to $regex matching. "
                      "Run: python create_indexes.py")
        except Exception as e:
            print(f"WARNING: Cannot verify regular indexes: {e}")

        self._index_checked = True

    @property
    def model(self):
        if self._model is None:
            self._model = SentenceTransformer("all-MiniLM-L6-v2")
        return self._model

    @property
    def db(self):
        if self._client is None:
            self._client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
            self._db = self._client[DB_NAME]
            self._ensure_vector_index()
        return self._db

    def get_user(self, user_id):
        u = self.db["users"].find_one({"user_id": user_id}, {"_id": 0})
        return u

    def build_user_embedding(self, user, interactions, url_to_item):
        embeds = []
        cats = user.get("preferred_categories", [])
        if cats:
            texts = [CATEGORY_DESCRIPTIONS.get(c, c) for c in cats]
            cat_emb = self.model.encode(texts, normalize_embeddings=True)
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

    def semantic_search(self, user_emb, top_k=50):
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
            {"$project": {"_id": 0, "item_id": 1, "title": 1, "price": 1, "url": 1,
                          "location": 1, "date_posted": 1, "category": 1,
                          "source": 1, "images": 1, "condition": 1, "semanticScore": 1}},
        ]
        return list(self.db["items"].aggregate(pipeline))

    def collaborative_filter(self, user_id, user_item_urls, url_to_item, top_k=50):
        """Find items liked by similar users (users who interacted with same items)."""
        if not user_item_urls:
            return []

        # Find similar users
        similar = list(self.db["interactions"].aggregate([
            {"$match": {"item_url": {"$in": list(user_item_urls)}, "user_id": {"$ne": user_id}}},
            {"$group": {"_id": "$user_id", "overlap": {"$sum": 1}}},
            {"$sort": {"overlap": -1}},
            {"$limit": 50},
        ]))
        similar_ids = [s["_id"] for s in similar]
        user_overlap = {s["_id"]: s["overlap"] for s in similar}
        if not similar_ids:
            return []

        # Get items interacted by similar users (excluding user's own)
        candidate_interactions = list(self.db["interactions"].find(
            {"user_id": {"$in": similar_ids}, "item_url": {"$nin": list(user_item_urls)}}
        ))

        # Score items: sum of (overlap_weight * event_weight)
        event_w = {"purchase": 5, "chat": 4, "save": 3, "click": 2}
        item_scores = defaultdict(float)
        for ia in candidate_interactions:
            ow = user_overlap.get(ia["user_id"], 1)
            ew = event_w.get(ia["event_type"], 1)
            item_scores[ia["item_url"]] += ow * ew

        # Sort and take top_k
        ranked = sorted(item_scores.items(), key=lambda x: -x[1])[:top_k]

        out = []
        max_score = ranked[0][1] if ranked else 1
        for url, score in ranked:
            item = url_to_item.get(url)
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
                    "images": item.get("images", []),
                    "condition": item.get("condition", ""),
                    "collaborativeScore": min(score / max_score, 1.0),
                })
        return out

    def parse_price(self, val):
        if val is None:
            return None
        if isinstance(val, (int, float)):
            return float(val)
        s = str(val).replace(" ", "").replace(",", "").replace(".", "")
        nums = re.findall(r'\d+', s)
        return float(nums[0]) if nums else None

    def freshness_score(self, date_str):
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

    def price_fit_score(self, price_val, avg, std):
        if price_val is None or avg is None or std is None or std < 1:
            return 0.5
        z = abs(price_val - avg) / std
        return max(0, min(1, 1 - z / 3.0))

    def rerank(self, semantic_items, collab_items, user_interactions, top_n=10):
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
            pn = self.parse_price(p) if isinstance(p, str) else (float(p) if isinstance(p, (int, float)) else None)
            if pn and pn > 0:
                price_vals.append(pn)
        avg_p = sum(price_vals) / len(price_vals) if price_vals else None
        std_p = (sum((v - avg_p) ** 2 for v in price_vals) / len(price_vals)) ** 0.5 if len(price_vals) > 1 else None

        for item in candidates:
            sem = item.get("semanticScore", 0)
            col = item.get("collaborativeScore", 0)
            fresh = self.freshness_score(item.get("date_posted"))
            price_val = self.parse_price(item.get("price"))
            pfit = self.price_fit_score(price_val, avg_p, std_p)
            score = W_SEM_DEFAULT * sem + W_COL_DEFAULT * col + W_FRESH_RERANK * fresh + W_PFIT_RERANK * pfit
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

            # Deal Score 0-100
            deal_score = min(100, int((item.get("semanticScore", 0) * DS_SEM +
                                       item.get("collaborativeScore", 0) * DS_COL +
                                       item.get("freshnessScore", 0) * DS_FRESH +
                                       item.get("priceFitScore", 0) * DS_PFIT) * 100))

            # Sustainability badge (deterministic based on item_id)
            seed = int(hashlib.md5(str(item["item_id"]).encode()).hexdigest(), 16) % 1000
            sustainability = {
                "co2_saved_kg": round(10 + (seed / 1000) * 140, 1),
                "message": "Mua lại món này giúp giảm rác thải điện tử và tiết kiệm tài nguyên",
            }

            results.append({
                "rank": len(results) + 1,
                "item_id": item["item_id"],
                "title": item.get("title", ""),
                "price": item.get("price", ""),
                "url": item.get("url", ""),
                "images": item.get("images", []),
                "location": item.get("location", ""),
                "category": item.get("category", ""),
                "source": item.get("source", ""),
                "condition": item.get("condition", ""),
                "semanticScore": item.get("semanticScore", 0),
                "collaborativeScore": item.get("collaborativeScore", 0),
                "freshnessScore": item.get("freshnessScore", 0),
                "priceFitScore": item.get("priceFitScore", 0),
                "final_score": item["final_score"],
                "deal_score": deal_score,
                "sustainability": sustainability,
                "reasons": reasons,
            })
        return results

    def recommend(self, user_id, top_n=10):
        """Hybrid recommendation: semantic + collaborative filtering + rerank."""
        user = self.get_user(user_id)
        if not user:
            return None

        uid = user["user_id"]
        interactions = list(self.db["interactions"].find({"user_id": uid}))
        items = list(self.db["items"].find(
            {"embedding": {"$exists": True, "$ne": []}},
            {"_id": 0}
        ).limit(500))

        url_to_item = {}
        for it in items:
            if it.get("url") and it.get("embedding"):
                url_to_item[it["url"]] = it

        user_emb = self.build_user_embedding(user, interactions, url_to_item)
        if user_emb is None:
            cats = user.get("preferred_categories", [])
            if cats:
                texts = [CATEGORY_DESCRIPTIONS.get(c, c) for c in cats]
                cat_emb = self.model.encode(texts, normalize_embeddings=True)
                user_emb = cat_emb.mean(axis=0).tolist()

        if not user_emb:
            return []

        semantic_items = self.semantic_search(user_emb, top_k=50)
        user_item_urls = {iao["item_url"] for iao in interactions if iao["user_id"] == uid}
        collab_items = self.collaborative_filter(uid, user_item_urls, url_to_item, top_k=50)
        user_interactions_list = [iao for iao in interactions if iao["user_id"] == uid]
        results = self.rerank(semantic_items, collab_items, user_interactions_list, top_n=top_n)
        results.sort(key=lambda x: x["rank"])

        self.db["recommendation_logs"].insert_one({
            "user_id": uid,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "top_n": len(results),
            "recommendations": [{"item_id": r["item_id"], "rank": r["rank"],
                                 "final_score": r["final_score"], "reasons": r["reasons"]} for r in results],
            "pipeline_summary": {
                "semantic_candidates": len(semantic_items),
                "collaborative_candidates": len(collab_items),
                "final_reranked": len(results),
            }
        })

        return results

    def home_feed(self, user_id=None, limit=10):
        """Build homepage sections: recently added, trending, nearby, recommended."""
        items_coll = self.db["items"]

        # Recently Added
        recently = list(items_coll.find({}, {"_id": 0, "embedding": 0}).sort(
            [("crawled_at", -1)]).limit(limit))

        # Trending: aggregate from interactions
        trending_pipe = [
            {"$group": {"_id": "$item_url", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": limit},
        ]
        trending_urls = [r["_id"] for r in self.db["interactions"].aggregate(trending_pipe)]
        trending_items = []
        for url in trending_urls:
            item = items_coll.find_one({"url": url}, {"_id": 0, "embedding": 0})
            if item:
                trending_items.append(item)

        # Nearby: group by location
        all_items = list(items_coll.find({}, {"_id": 0, "embedding": 0}).limit(200))
        locations = defaultdict(list)
        for it in all_items:
            loc = it.get("location", "Không xác định")
            locations[loc].append(it)
        nearby = []
        for loc, its in locations.items():
            for it in its[:3]:
                nearby.append(it)
            if len(nearby) >= limit:
                break

        # Recommended
        recs = []
        if user_id:
            recs = self.recommend(user_id, top_n=limit)

        return {
            "recently_added": recently[:limit],
            "trending": trending_items[:limit],
            "nearby": nearby[:limit],
            "recommended": recs[:limit] if recs else [],
        }

    def search_items(self, *, query=None, category=None, budget=None, budget_min=None, persona=None,
                     location=None, brand=None, prefer_battery=False, prefer_fresh=False,
                     user_id=None, top_n=10) -> list:
        """Search and score items based on structured params."""
        search_text = query or " ".join(filter(None, [category or "", brand or "", str(budget or "")])) or "đồ cũ"
        query_emb = self.model.encode(search_text, normalize_embeddings=True).tolist()

        # Use larger candidate pool when location/budget filters are active
        has_filters = bool(location and location != "nearby") or bool(budget or budget_min) or bool(prefer_battery)
        vs_limit = 500 if has_filters else 100
        vs_candidates = 1000 if has_filters else 200

        # Pre-filter inside $vectorSearch when category is known (more efficient)
        # Falls back to client-side filtering if Atlas index doesn't support pre-filter
        vs_stage = {
            "$vectorSearch": {
                "index": "items_embedding_index", "path": "embedding",
                "queryVector": query_emb, "numCandidates": vs_candidates, "limit": vs_limit,
            }
        }
        if category:
            vs_stage["$vectorSearch"]["filter"] = {"category": {"$eq": category}}

        try:
            all_items = list(self.db["items"].aggregate([
                vs_stage,
                {"$addFields": {"semanticScore": {"$meta": "vectorSearchScore"}}},
                {"$project": {"_id": 0, "embedding": 0}},
            ]))
        except Exception:
            # Fallback: remove pre-filter and do client-side filtering
            vs_stage["$vectorSearch"].pop("filter", None)
            all_items = list(self.db["items"].aggregate([
                vs_stage,
                {"$addFields": {"semanticScore": {"$meta": "vectorSearchScore"}}},
                {"$project": {"_id": 0, "embedding": 0}},
            ]))
            all_items = [it for it in all_items if it.get("category") == category]

        # Filter (category already pre-filtered in $vectorSearch when index supports it)
        if location and location != "nearby":
            loc_lower = location.lower()
            all_items = [it for it in all_items if loc_lower in (it.get("location") or "").lower()]
        if prefer_battery:
            battery_items = [it for it in all_items if "pin" in (it.get("title") or "").lower()]
            if battery_items:
                all_items = battery_items
        if budget or budget_min:
            all_items = [it for it in all_items if self.parse_price(it.get("price")) and (
                (not budget or self.parse_price(it.get("price")) <= budget * 1.2) and
                (not budget_min or self.parse_price(it.get("price")) >= budget_min * 0.8)
            )]

        # Score
        persona_prefs = {
            "student_cs": {"boost_cats": ["laptop-cu", "phu-kien"], "reason": "Phổ biến với sinh viên CNTT"},
            "student": {"boost_cats": ["laptop-cu", "ban-ghe-hoc-tap", "sach-giao-trinh"], "reason": "Phù hợp cho sinh viên"},
            "office": {"boost_cats": ["laptop-cu", "do-gia-dung"], "reason": "Phù hợp cho nhân viên văn phòng"},
            "freelancer": {"boost_cats": ["laptop-cu", "phu-kien"], "reason": "Phù hợp cho freelancer"},
        }

        price_vals = [self.parse_price(it.get("price")) for it in all_items if self.parse_price(it.get("price"))]
        avg_p = sum(price_vals) / len(price_vals) if price_vals else None
        std_p = (sum((v - avg_p) ** 2 for v in price_vals)) ** 0.5 if len(price_vals) > 1 else None

        w_sem, w_fresh, w_pfit = W_SEM_DEFAULT, W_FRESH_DEFAULT, W_PFIT_DEFAULT
        if prefer_fresh:
            w_fresh += 0.20
            w_sem = max(0.30, w_sem - 0.10)

        scored = []
        for it in all_items:
            sem = it.get("semanticScore", 0)
            fresh = self.freshness_score(it.get("date_posted"))
            price_val = self.parse_price(it.get("price"))
            pfit = self.price_fit_score(price_val, avg_p, std_p)
            title_lower = (it.get("title") or "").lower()

            brand_mul = 1.0
            if brand and brand.lower() in title_lower:
                brand_mul = 2.0
            elif brand:
                brand_mul = 0.3

            persona_boost = 0
            persona_reason = None
            if persona and persona in persona_prefs:
                prefs = persona_prefs[persona]
                if it.get("category") in prefs["boost_cats"]:
                    persona_boost = 0.15
                    persona_reason = prefs["reason"]

            score = (w_sem * sem + w_fresh * fresh + w_pfit * pfit) * brand_mul + persona_boost

            reasons = []
            if persona_reason: reasons.append(persona_reason)
            if sem > 0.5: reasons.append("Phù hợp với nhu cầu của bạn")
            if sem > 0.4 and brand: reasons.append("Đúng hãng bạn cần")
            if fresh > 0.8: reasons.append("Tin mới đăng")
            if pfit > 0.7: reasons.append("Giá phù hợp với bạn")
            if not reasons: reasons.append("Gợi ý cho bạn")

            scored.append({
                "item_id": it["item_id"], "title": it.get("title", ""), "price": it.get("price", ""),
                "url": it.get("url", ""), "images": it.get("images", []), "location": it.get("location", ""),
                "category": it.get("category", ""), "source": it.get("source", ""), "condition": it.get("condition", ""),
                "semanticScore": sem, "final_score": round(score, 4),
                "deal_score": min(100, int(score * 100)), "reasons": reasons,
            })

        scored.sort(key=lambda x: x["final_score"], reverse=True)
        return scored[:top_n]

    def get_item(self, item_id: str):
        """Fetch single item by ID (embedding excluded)."""
        item = self.db["items"].find_one({"item_id": item_id}, {"_id": 0, "embedding": 0})
        return item

    def hybrid_search(self, query: str, category=None, top_n=20) -> list:
        """Hybrid search combining vector ($vectorSearch) and full-text ($text).

        Uses Reciprocal Rank Fusion (RRF) to merge results from both methods.
        Falls back to $regex matching if text index is missing.
        """
        # 1. Vector search
        query_emb = self.model.encode(query, normalize_embeddings=True).tolist()
        vs_stage = {
            "$vectorSearch": {
                "index": "items_embedding_index", "path": "embedding",
                "queryVector": query_emb, "numCandidates": 1000, "limit": 500,
            }
        }
        if category:
            vs_stage["$vectorSearch"]["filter"] = {"category": {"$eq": category}}
        try:
            vector_results = list(self.db["items"].aggregate([
                vs_stage,
                {"$addFields": {"vs_score": {"$meta": "vectorSearchScore"}}},
                {"$project": {"_id": 0, "embedding": 0}},
            ]))
        except Exception:
            vs_stage["$vectorSearch"].pop("filter", None)
            vec = list(self.db["items"].aggregate([
                vs_stage,
                {"$addFields": {"vs_score": {"$meta": "vectorSearchScore"}}},
                {"$project": {"_id": 0, "embedding": 0}},
            ]))
            vector_results = [it for it in vec if it.get("category") == category] if category else vec

        # 2. Full-text search
        try:
            text_results = list(self.db["items"].aggregate([
                {"$match": {"$text": {"$search": query}}},
                {"$addFields": {"ts_score": {"$meta": "textScore"}}},
                {"$project": {"_id": 0, "embedding": 0}},
                {"$limit": 100},
            ]))
            has_text_index = True
        except Exception:
            # Fallback: $regex matching if text index is missing
            has_text_index = False
            tokens = query.lower().split()
            token_re = "|".join(re.escape(t) for t in tokens if len(t) > 1)
            text_results = list(self.db["items"].aggregate([
                {"$match": {"$or": [
                    {"title": {"$regex": token_re, "$options": "i"}},
                    {"description": {"$regex": token_re, "$options": "i"}},
                ]}} if token_re else {"$match": {}},
                {"$addFields": {"ts_score": 0.5}},
                {"$project": {"_id": 0, "embedding": 0}},
                {"$limit": 100},
            ]))

        # 3. RRF merge
        rrf_k = 60
        combined = {}

        for rank, item in enumerate(vector_results):
            iid = item["item_id"]
            rrf = 1.0 / (rrf_k + rank + 1)
            combined[iid] = {
                "item": item, "rrf_score": rrf,
                "vs_score": item.get("vs_score", 0), "ts_score": 0,
            }

        for rank, item in enumerate(text_results):
            iid = item["item_id"]
            rrf = 1.0 / (rrf_k + rank + 1)
            ts = item.get("ts_score", 0)
            if iid in combined:
                combined[iid]["rrf_score"] += rrf
                combined[iid]["ts_score"] = ts
            else:
                combined[iid] = {
                    "item": item, "rrf_score": rrf,
                    "vs_score": 0, "ts_score": ts,
                }
        sorted_items = sorted(combined.values(), key=lambda x: -x["rrf_score"])

        results = []
        for entry in sorted_items[:top_n]:
            it = entry["item"]
            results.append({
                "item_id": it["item_id"],
                "title": it.get("title", ""),
                "price": it.get("price", ""),
                "url": it.get("url", ""),
                "images": it.get("images", []),
                "location": it.get("location", ""),
                "category": it.get("category", ""),
                "source": it.get("source", ""),
                "condition": it.get("condition", ""),
                "vs_score": round(entry["vs_score"], 4),
                "ts_score": round(entry["ts_score"], 4),
                "rrf_score": round(entry["rrf_score"], 4),
                "hybrid_score": round(0.6 * entry["vs_score"] + 0.4 * entry["ts_score"], 4),
            })
        return results

    def dashboard_stats(self):
        """Aggregate counts and distributions for the admin dashboard."""
        stats = {
            "total_items": self.db["items"].count_documents({}),
            "total_users": self.db["users"].count_documents({}),
            "total_interactions": self.db["interactions"].count_documents({}),
            "total_recommendations": self.db["recommendation_logs"].count_documents({}),
            "total_feedback": self.db["feedback_logs"].count_documents({}) if "feedback_logs" in self.db.list_collection_names() else 0,
        }

        # Top categories
        cat_pipe = [
            {"$group": {"_id": "$category", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": 5},
        ]
        stats["top_categories"] = list(self.db["items"].aggregate(cat_pipe))

        # Event distribution
        event_pipe = [
            {"$group": {"_id": "$event_type", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ]
        stats["event_distribution"] = list(self.db["interactions"].aggregate(event_pipe))

        # Source distribution
        source_pipe = [
            {"$group": {"_id": "$source", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ]
        stats["source_distribution"] = list(self.db["items"].aggregate(source_pipe))

        return stats
