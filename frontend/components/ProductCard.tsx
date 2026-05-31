"use client";

import Link from "next/link";
import type { Item, Recommendation } from "@/lib/api";
import ReasonChips from "./ReasonChips";

interface ProductCardProps {
  item: Item | Recommendation;
  variant?: "default" | "swipe";
  showReasons?: boolean;
  showDealScore?: boolean;
}

function formatPrice(price: number | string): string {
  const n = typeof price === "string" ? parseFloat(price.replace(/[^\d]/g, "")) : price;
  if (!n) return String(price);
  return new Intl.NumberFormat("vi-VN").format(n) + "₫";
}

const CAT_LABELS: Record<string, string> = {
  "laptop-cu": "Laptop",
  "dien-thoai-cu": "Điện thoại",
  "sach-giao-trinh": "Sách",
  "ban-ghe-hoc-tap": "Bàn ghế",
  "phu-kien": "Phụ kiện",
  "do-gia-dung": "Đồ gia dụng",
};

export default function ProductCard({ item, variant = "default", showReasons = false, showDealScore = false }: ProductCardProps) {
  const rec = item as Recommendation;
  const imageUrl = item.images?.[0] || "/placeholder.svg";

  return (
    <Link href={`/item/${item.item_id}`} className="block group">
      <div className="rounded-2xl border border-slate-200 bg-white shadow-sm transition-all duration-300 hover:-translate-y-1 hover:shadow-xl overflow-hidden">
        {/* Zone 1: Image */}
        <div className="relative h-36 md:h-48 w-full bg-slate-100 overflow-hidden">
          <img
            src={imageUrl}
            alt={item.title}
            className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
            loading="lazy"
          />
          {rec.sustainability && (
            <span className="absolute top-2 left-2 bg-emerald-100 text-emerald-800 text-[11px] font-medium px-2 py-0.5 rounded-full flex items-center gap-1 shadow-sm">
              🌱 Tiết kiệm CO₂
            </span>
          )}
          {showDealScore && rec.deal_score !== undefined && (
            <span className="absolute top-2 right-2 bg-primary text-white text-[11px] font-bold px-2 py-0.5 rounded-full shadow-sm">
              {Math.round(rec.deal_score)} điểm
            </span>
          )}
          <span className="absolute bottom-2 left-2 bg-white/90 text-slate-700 text-[11px] font-medium px-2 py-0.5 rounded-full shadow-sm">
            {CAT_LABELS[item.category] || item.category}
          </span>
        </div>

        {/* Zone 2: Meta */}
        <div className="p-3 md:p-4">
          <h3 className="font-semibold text-slate-800 text-sm leading-snug line-clamp-2 min-h-[2.5rem]">
            {item.title}
          </h3>
          <p className="text-primary font-bold text-base md:text-lg mt-1">{formatPrice(item.price)}</p>
          <div className="flex items-center gap-1 mt-1.5 text-slate-400 text-xs">
            <svg className="w-3.5 h-3.5 flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 11a3 3 0 11-6 0 3 3 0 016 0z" />
            </svg>
            <span>{item.location || "Toàn quốc"}</span>
          </div>

          {/* Zone 3: Reasons */}
          {variant === "swipe" && rec.reasons && rec.reasons.length > 0 && (
            <div className="mt-3 text-xs text-slate-400 border-t border-slate-100 pt-2">
              💡 {rec.reasons[0]}
            </div>
          )}
          {showReasons && rec.reasons && (
            <div className="mt-2">
              <ReasonChips reasons={rec.reasons} />
            </div>
          )}
        </div>
      </div>
    </Link>
  );
}
