# -*- coding: utf-8 -*-
import json, os
from typing import Optional

import groq

from dotenv import load_dotenv
load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise RuntimeError("GROQ_API_KEY not set in .env")
MODEL = "llama-3.3-70b-versatile"

client = groq.Groq(api_key=GROQ_API_KEY)

SYSTEM_PROMPT = """Bạn là AI shopping copilot cho chợ đồ cũ Việt Nam.

Nhiệm vụ của bạn là hiểu nhu cầu người dùng từ hội thoại và trả về JSON.

Danh mục sản phẩm: laptop-cu, dien-thoai-cu, sach-giao-trinh, ban-ghe-hoc-tap, phu-kien, do-gia-dung
Persona: student_cs (sinh viên CNTT), student (sinh viên), office (nhân viên văn phòng), freelancer

Quy tắc:
- Nếu người dùng nói về bản thân (vd "tôi là sinh viên CNTT"), set persona
- Nếu người dùng nói về sản phẩm, set category + budget + location + brand nếu có
- Nếu người dùng yêu cầu rẻ hơn, gần hơn, mới hơn, pin tốt hơn, set refinements tương ứng
- Nếu là chào hỏi hoặc cảm ơn, intent = "chit_chat"
- Nếu có action (tìm kiếm, yêu cầu), intent = "search"
- Nếu refine yêu cầu cũ, intent = "refine" và copy các field cũ từ context

Trả về JSON (không markdown, không giải thích). intent phải là một trong: "search", "refine", "chit_chat". Ví dụ:
{
  "intent": "search",
  "category": null | tên danh mục,
  "budget": null | số tiền (VND),
  "persona": null | tên persona,
  "location": null | tên quận/huyện,
  "brand": null | tên hãng,
  "refinements": {
    "cheaper": bool,
    "expensive": bool,
    "closer": bool,
    "newer": bool,
    "better_battery": bool
  },
  "message": "câu trả lời tự nhiên bằng tiếng Việt, ngắn gọn"
}"""

# In-memory session store: {user_id: {"history": [...], "context": {...}}}
# Note: In-memory only — acceptable for demo/hackathon.
# For production, replace with Redis or a MongoDB `sessions` collection.
sessions: dict = {}


def get_session(user_id: str) -> dict:
    if user_id not in sessions:
        sessions[user_id] = {"history": [], "context": {}}
    return sessions[user_id]


def clear_session(user_id: str):
    if user_id in sessions:
        del sessions[user_id]


def process_chat(query: str, user_id: str = "U00001") -> dict:
    session = get_session(user_id)
    # Cap history to prevent memory leak (last 10 exchanges = 20 messages)
    session["history"] = session["history"][-20:]
    history = session["history"]
    ctx = session["context"]

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
    ]
    for h in history[-6:]:  # last 3 exchanges
        messages.append(h)
    messages.append({"role": "user", "content": query})

    try:
        resp = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.1,
            response_format={"type": "json_object"},
        )
        parsed = json.loads(resp.choices[0].message.content)
    except Exception as e:
        print(f"[agent] LLM call failed: {e}")
        return {
            "intent": "chit_chat",
            "query": query,
            "message": "Xin lỗi, AI đang tạm thời bận. Bạn vui lòng thử lại sau ít phút!",
            "parsed": {"category": None, "budget": None, "persona": None},
            "context": ctx,
            "_agent_context": ctx,
            "results": [],
        }

    intent = parsed.get("intent") or "search"

    if intent == "chit_chat":
        history.append({"role": "user", "content": query})
        history.append({"role": "assistant", "content": parsed.get("message", "")})
        return {
            "intent": "chit_chat",
            "query": query,
            "message": parsed.get("message", "Cảm ơn bạn!"),
            "parsed": {"category": None, "budget": None, "persona": parsed.get("persona")},
            "context": ctx,
            "_agent_context": ctx,
            "results": ctx.get("_prev_results", []),
        }

    # Validate and merge parsed fields with existing context
    VALID_CATEGORIES = {"laptop-cu", "dien-thoai-cu", "sach-giao-trinh", "ban-ghe-hoc-tap", "phu-kien", "do-gia-dung"}
    VALID_PERSONAS = {"student_cs", "student", "office", "freelancer"}
    VALID_BRANDS = {"acer", "lenovo", "thinkpad", "dell", "hp", "macbook", "asus", "msi", "apple", "lg", "sony"}

    if parsed.get("category") and parsed["category"] in VALID_CATEGORIES:
        ctx["category"] = parsed["category"]
    if parsed.get("budget") and isinstance(parsed["budget"], (int, float)) and parsed["budget"] > 0 and parsed["budget"] < 1e12:
        ctx["budget"] = parsed["budget"]
    if parsed.get("persona") and parsed["persona"] in VALID_PERSONAS:
        ctx["persona"] = parsed["persona"]
    if parsed.get("location") and isinstance(parsed["location"], str) and len(parsed["location"]) <= 100:
        ctx["location"] = parsed["location"]
    if parsed.get("brand") and isinstance(parsed["brand"], str) and parsed["brand"].lower() in VALID_BRANDS:
        ctx["brand"] = parsed["brand"].lower()

    ref = parsed.get("refinements", {})
    if ref.get("cheaper") and ctx.get("budget"):
        ctx["budget"] = ctx["budget"] * 0.7
    if ref.get("expensive"):
        if ctx.get("budget"):
            # Raise both floor and ceiling
            old_budget = ctx.get("_original_budget") or ctx["budget"]
            ctx["_budget_min"] = old_budget * 0.8
            ctx["budget"] = old_budget * 1.3
        else:
            ctx["budget"] = 10000000
    if ref.get("closer"):
        ctx["location"] = ctx.get("location") or "nearby"
    if ref.get("better_battery"):
        ctx["prefer_battery"] = True
    if ref.get("newer"):
        ctx["prefer_fresh"] = True

    history.append({"role": "user", "content": query})
    history.append({"role": "assistant", "content": parsed.get("message", "")})

    return {
        "intent": intent,
        "query": query,
        "message": parsed.get("message", f"Đang tìm theo nhu cầu của bạn..."),
        "parsed": {
            "category": ctx.get("category"),
            "budget": ctx.get("budget"),
            "persona": ctx.get("persona"),
        },
        "context": dict(ctx),
        "_agent_context": ctx,  # for recommender to use
    }
