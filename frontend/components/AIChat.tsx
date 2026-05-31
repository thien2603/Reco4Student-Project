"use client";

import { useState, useRef, useEffect } from "react";
import SearchBar from "./SearchBar";
import ProductCard from "./ProductCard";
import Link from "next/link";
import { api, type ChatResult } from "@/lib/api";

const USER_ID = "U00001";

interface Message {
  role: "user" | "assistant";
  content: string;
  results?: ChatResult["results"];
  parsed?: ChatResult["parsed"];
}

export default function AIChat() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [context, setContext] = useState<Record<string, unknown> | undefined>(undefined);
  const listRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (open && messages.length === 0) {
      const welcome: Message = {
        role: "assistant",
        content: "Chào bạn! Tôi là trợ lý mua sắm AI. Hãy cho tôi biết bạn cần gì?\n\n💡 **Ví dụ:**\n- \"Cần laptop 8 triệu\"\n- \"Tìm sách giáo trình\"\n- \"Tôi là sinh viên CNTT\"",
      };
      setMessages([welcome]);
    }
  }, [open, messages.length]);

  useEffect(() => {
    if (listRef.current) {
      listRef.current.scrollTop = listRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSearch = async (query: string) => {
    const userMsg: Message = { role: "user", content: query };
    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);

    try {
      const result = await api.chat(query, USER_ID, context);
      setContext(result.context as Record<string, unknown>);

      const assistantMsg: Message = {
        role: "assistant",
        content: result.message,
        results: result.results,
        parsed: result.parsed,
      };
      setMessages((prev) => [...prev, assistantMsg]);
    } catch (e) {
      const errMsg: Message = {
        role: "assistant",
        content: "❌ Rất tiếc, không thể tìm kiếm ngay lúc này. Vui lòng thử lại sau!",
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <>
      <button
        onClick={() => setOpen(!open)}
        className="fixed bottom-4 right-4 md:bottom-6 md:right-6 bg-primary text-white p-4 rounded-full shadow-lg hover:bg-indigo-700 hover:scale-110 transition-all z-50"
        aria-label="AI Copilot"
      >
        {open ? "✕" : "💬"}
      </button>

      {open && (
        <div className="fixed bottom-20 right-4 md:bottom-24 md:right-6 w-[calc(100vw-2rem)] max-w-lg md:w-[32rem] bg-white rounded-2xl shadow-2xl border border-slate-200 flex flex-col z-50 overflow-hidden" style={{ maxHeight: "min(42rem, 85vh)" }}>
          {/* Header */}
          <div className="bg-primary text-white px-5 py-4 flex items-center justify-between flex-shrink-0">
            <div className="flex items-center gap-3">
              <span className="text-2xl">🤖</span>
              <div>
                <span className="font-semibold">AI Shopping Copilot</span>
                <p className="text-xs text-white/70 mt-0.5">Trò chuyện để tìm đồ cũ phù hợp</p>
              </div>
            </div>
            <button onClick={() => setOpen(false)} className="text-white/70 hover:text-white transition text-lg">✕</button>
          </div>

          {/* Messages */}
          <div ref={listRef} className="flex-1 overflow-y-auto px-5 py-4 space-y-4" style={{ maxHeight: "24rem" }}>
            {messages.map((msg, i) => (
              <div key={i}>
                {msg.role === "user" ? (
                  <div className="flex justify-end">
                    <div className="bg-primary/10 text-slate-800 rounded-2xl rounded-br-md px-4 py-2.5 max-w-[85%] text-sm whitespace-pre-wrap">
                      {msg.content}
                    </div>
                  </div>
                ) : (
                  <div className="flex justify-start">
                    <div className="bg-slate-100 text-slate-700 rounded-2xl rounded-bl-md px-4 py-2.5 max-w-[90%] text-sm whitespace-pre-wrap">
                      {msg.content}
                    </div>
                  </div>
                )}

                {/* Results inline */}
                {msg.results && msg.results.length > 0 && (
                  <div className="mt-3 ml-2 space-y-2">
                    {msg.results.slice(0, 3).map((item) => (
                      <Link
                        key={item.item_id}
                        href={`/item/${item.item_id}`}
                        className="flex items-center gap-3 bg-white rounded-xl border border-slate-200 p-3 hover:border-primary hover:shadow-sm transition-all"
                      >
                        <div className="w-16 h-16 rounded-lg bg-slate-100 overflow-hidden flex-shrink-0">
                          <img src={item.images?.[0] || "/placeholder.svg"} alt="" className="w-full h-full object-cover" loading="lazy" />
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-medium text-slate-800 line-clamp-1">{item.title}</p>
                          <p className="text-primary font-bold text-sm mt-0.5">
                            {new Intl.NumberFormat("vi-VN").format(typeof item.price === "string" ? parseFloat(item.price.replace(/[^\d]/g, "")) : item.price)}₫
                          </p>
                          <div className="flex items-center gap-2 mt-0.5">
                            <span className="text-[11px] text-slate-400">{item.location || "Toàn quốc"}</span>
                            {item.deal_score && (
                              <span className="text-[11px] font-semibold text-emerald-600">{item.deal_score} điểm</span>
                            )}
                          </div>
                          {item.reasons && item.reasons.length > 0 && (
                            <div className="flex flex-wrap gap-1 mt-1.5">
                              {item.reasons.slice(0, 2).map((reason, ri) => (
                                <span key={ri} className="text-[10px] bg-emerald-50 text-emerald-700 px-1.5 py-0.5 rounded-full">
                                  ✓ {reason}
                                </span>
                              ))}
                            </div>
                          )}
                        </div>
                      </Link>
                    ))}
                    {msg.results.length > 3 && (
                      <p className="text-xs text-slate-400 text-center pt-1">
                        + {msg.results.length - 3} kết quả khác
                      </p>
                    )}
                  </div>
                )}
              </div>
            ))}

            {loading && (
              <div className="flex justify-start">
                <div className="bg-slate-100 rounded-2xl rounded-bl-md px-4 py-3">
                  <span className="inline-flex gap-1">
                    <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                    <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                    <span className="w-2 h-2 bg-slate-400 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
                  </span>
                </div>
              </div>
            )}
          </div>

          {/* Input */}
          <div className="border-t border-slate-200 px-4 py-3 flex-shrink-0">
            <SearchBar onSearch={handleSearch} placeholder="Nhập nhu cầu của bạn..." />
          </div>
        </div>
      )}
    </>
  );
}
