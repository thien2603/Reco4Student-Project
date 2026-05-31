# -*- coding: utf-8 -*-
import sys, io, json
from datetime import datetime, timezone
from enum import Enum
from typing import Optional

from bson import ObjectId
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from recommender_service import RecommenderService
import agent


def convert_objectids(obj):
    """Recursively convert ObjectId → str in dicts/lists."""
    if isinstance(obj, ObjectId):
        return str(obj)
    if isinstance(obj, dict):
        return {k: convert_objectids(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [convert_objectids(v) for v in obj]
    if isinstance(obj, datetime):
        return obj.isoformat()
    return obj


class SafeJSONResponse(JSONResponse):
    def render(self, content):
        return super().render(convert_objectids(content))


app = FastAPI(title="SecondHand RecSys API", default_response_class=SafeJSONResponse)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

svc = RecommenderService()

def get_db():
    return svc.db


# ── Models ────────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    query: str
    user_id: Optional[str] = None
    context: Optional[dict] = None


class FeedbackAction(str, Enum):
    like = "like"
    skip = "skip"
    dislike = "dislike"
    cheaper = "cheaper"
    closer = "closer"
    similar = "similar"
    more_diverse = "more_diverse"


class FeedbackRequest(BaseModel):
    user_id: str
    item_id: str
    action: FeedbackAction
    item_url: Optional[str] = None


# ── Endpoints ─────────────────────────────────────────────────────
@app.get("/health")
def health():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/home-feed")
def home_feed(user_id: Optional[str] = None):
    try:
        feed = svc.home_feed(user_id=user_id, limit=10)
        return feed
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/recommend/{user_id}")
def recommend(user_id: str, top_n: int = 10):
    try:
        results = svc.recommend(user_id, top_n=top_n)
        if results is None:
            raise HTTPException(status_code=404, detail="User not found")
        return {"user_id": user_id, "recommendations": results}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat")
def chat(body: ChatRequest):
    try:
        # Step 1: Agent parses intent
        agent_result = agent.process_chat(body.query, body.user_id or "U00001")
        ctx = agent_result.get("_agent_context", {})

        if agent_result.get("intent") == "chit_chat":
            return agent_result

        # Use original query for vector search (preserve across refinements)
        original_query = ctx.get("_original_query") or body.query
        if not ctx.get("_original_query"):
            ctx["_original_query"] = body.query
        if not ctx.get("_original_budget") and ctx.get("budget"):
            ctx["_original_budget"] = ctx["budget"]

        # Step 2: Search items with structured params
        results = svc.search_items(
            query=original_query,
            category=ctx.get("category"),
            budget=ctx.get("budget"),
            budget_min=ctx.get("_budget_min"),
            persona=ctx.get("persona"),
            location=ctx.get("location"),
            brand=ctx.get("brand"),
            prefer_battery=ctx.get("prefer_battery", False),
            prefer_fresh=ctx.get("prefer_fresh", False),
            user_id=body.user_id,
        )

        ctx["_prev_results"] = results
        agent.sessions.setdefault(body.user_id or "U00001", {})["context"] = ctx

        # Build rich message
        ctx_info = []
        if ctx.get("category"): ctx_info.append(f"📂 {ctx['category']}")
        if ctx.get("budget"): ctx_info.append(f"💰 {ctx['budget']/1e6:.1f}tr".replace('.0tr','tr'))
        if ctx.get("persona"): ctx_info.append(f"👤 {ctx['persona']}")
        ctx_str = f" ({', '.join(ctx_info)})" if ctx_info else ""

        if not results:
            message = f"Xin lỗi, không tìm thấy sản phẩm phù hợp với '{body.query}'."
        else:
            message = agent_result.get("message", f"Có {len(results)} kết quả phù hợp{ctx_str}.")

        return {
            "query": body.query,
            "message": message,
            "parsed": agent_result["parsed"],
            "context": {k: v for k, v in ctx.items() if k != "_prev_results"},
            "results": results,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/feedback")
def feedback(body: FeedbackRequest):
    try:
        item = get_db()["items"].find_one({"item_id": body.item_id}, {"url": 1})
        item_url = body.item_url or (item["url"] if item else None)

        entry = {
            "user_id": body.user_id,
            "item_id": body.item_id,
            "item_url": item_url,
            "action": body.action.value,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        get_db()["feedback_logs"].insert_one(entry.copy())
        entry.pop("_id", None)
        return {"status": "logged", "feedback": entry}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/item/{item_id}")
def get_item(item_id: str):
    try:
        item = svc.get_item(item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        return item
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/hybrid-search")
def hybrid_search(query: str, category: Optional[str] = None, top_n: int = 20):
    """Hybrid search: $vectorSearch + $text with RRF fusion.
    Requires text index 'title_text_desc_text_idx' on items collection.
    """
    try:
        results = svc.hybrid_search(query, category=category, top_n=top_n)
        return {"query": query, "category": category, "total": len(results), "results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/dashboard/stats")
def dashboard_stats():
    try:
        stats = svc.dashboard_stats()
        return stats
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
