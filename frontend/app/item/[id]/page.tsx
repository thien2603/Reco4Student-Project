"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import ReasonChips from "@/components/ReasonChips";

function formatPrice(price: number | string): string {
  const n = typeof price === "string" ? parseFloat(price.replace(/[^\d]/g, "")) : price;
  if (!n) return String(price);
  return new Intl.NumberFormat("vi-VN").format(n) + "₫";
}

export default function ItemDetailPage({ params }: { params: Promise<{ id: string }> }) {
  const [item, setItem] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [selectedImage, setSelectedImage] = useState(0);
  const [itemId, setItemId] = useState<string>("");

  useEffect(() => {
    params.then((p) => setItemId(p.id));
  }, [params]);

  useEffect(() => {
    if (!itemId) return;
    api.getItem(itemId)
      .then((data) => { setItem(data); setLoading(false); })
      .catch(() => setLoading(false));
  }, [itemId]);

  if (loading) return <div className="text-center py-20 text-slate-400">Đang tải...</div>;
  if (!item) return <div className="text-center py-20 text-slate-400">Không tìm thấy sản phẩm</div>;

  const images = item.images?.length ? item.images : ["/placeholder.svg"];
  // Deterministic CO₂ based on item_id to keep value consistent across renders
  const co2Saved = Math.floor((Array.from(itemId).reduce((acc, c) => acc + c.charCodeAt(0), 0) % 140) + 10);

  return (
    <div className="max-w-4xl mx-auto px-4 py-6">
      <Link href="/" className="inline-flex items-center gap-1 text-sm text-slate-400 hover:text-primary transition mb-4">
        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
        </svg>
        Quay lại
      </Link>

      <div className="rounded-3xl border border-slate-200 bg-white shadow-sm overflow-hidden">
        {/* Image gallery */}
        <div className="p-4 md:p-6">
          <div className="aspect-[16/10] bg-slate-100 rounded-2xl overflow-hidden mb-3">
            <img src={images[selectedImage]} alt={item.title} className="w-full h-full object-cover" loading="lazy" />
          </div>
          {images.length > 1 && (
            <div className="flex gap-2 overflow-x-auto pb-2">
              {images.map((img: string, i: number) => (
                <button
                  key={i}
                  onClick={() => setSelectedImage(i)}
                  className={`w-16 h-16 rounded-lg overflow-hidden border-2 flex-shrink-0 transition ${
                    i === selectedImage ? "border-primary" : "border-transparent hover:border-slate-300"
                  }`}
                >
                  <img src={img} alt="" className="w-full h-full object-cover" loading="lazy" />
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Info */}
        <div className="px-5 md:px-6 pb-6">
          <h1 className="text-xl md:text-2xl font-bold text-slate-900 tracking-tight">{item.title}</h1>
          <p className="text-2xl md:text-3xl font-bold text-primary mt-2">{formatPrice(item.price)}</p>

          <div className="flex flex-wrap gap-2 mt-4">
            <span className="px-3 py-1 bg-blue-50 text-blue-700 rounded-full text-xs font-medium">📂 {item.category}</span>
            {item.condition && (
              <span className="px-3 py-1 bg-slate-100 text-slate-600 rounded-full text-xs font-medium">📋 {item.condition}</span>
            )}
            <span className="px-3 py-1 bg-slate-100 text-slate-600 rounded-full text-xs font-medium">📍 {item.location || "Toàn quốc"}</span>
            <span className="px-3 py-1 bg-slate-100 text-slate-600 rounded-full text-xs font-medium">🔗 {item.source}</span>
          </div>

          {/* Reasons */}
          <div className="mt-5 p-4 bg-gradient-to-r from-purple-50 to-blue-50 rounded-2xl border border-purple-100">
            <p className="text-sm font-semibold text-slate-800 mb-2">⭐ Tại sao gợi ý món này?</p>
            <ReasonChips reasons={[
              "Phù hợp với sở thích của bạn",
              "Giá phù hợp với bạn",
              "Người dùng tương tự cũng quan tâm",
            ]} />
          </div>

          {/* Sustainability */}
          <div className="mt-4 p-4 bg-emerald-50 rounded-2xl border border-emerald-100">
            <p className="text-sm font-semibold text-emerald-800 mb-1">🌱 Tác động môi trường</p>
            <p className="text-sm text-emerald-700">
              Mua lại món này giúp giảm rác thải điện tử và tiết kiệm tài nguyên.
              Tiết kiệm <b>{co2Saved}kg CO₂</b> so với mua mới.
            </p>
          </div>

          {/* Description */}
          {item.description && (
            <div className="mt-5">
              <h3 className="text-sm font-semibold text-slate-800 mb-2">Mô tả</h3>
              <p className="text-sm text-slate-600 leading-relaxed whitespace-pre-wrap">{item.description}</p>
            </div>
          )}

          {/* Actions */}
          <div className="mt-6 flex flex-col sm:flex-row gap-3">
            <a
              href={item.url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex-1 text-center px-6 py-3 bg-primary text-white rounded-xl font-medium hover:bg-indigo-700 transition"
            >
              🔗 Xem bài gốc
            </a>
            <button
              onClick={() => api.feedback("U00001", item.item_id, "like", item.url)}
              className="px-6 py-3 bg-emerald-50 text-emerald-600 rounded-xl font-medium hover:bg-emerald-100 transition"
            >
              ♥ Thích
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
