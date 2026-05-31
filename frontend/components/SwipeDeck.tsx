"use client";

import React, { useState, useRef, useCallback } from "react";
import TinderCard from "react-tinder-card";
import type { Recommendation } from "@/lib/api";
import { api } from "@/lib/api";
import ProductCard from "./ProductCard";
import { EmptyState } from "./Skeleton";

interface SwipeDeckProps {
  items: Recommendation[];
  userId?: string;
  onSwiped?: (item: Recommendation, action: string) => void;
}

export default function SwipeDeck({ items, userId = "U00001", onSwiped }: SwipeDeckProps) {
  const [currentIndex, setCurrentIndex] = useState(0);
  const [lastDirection, setLastDirection] = useState<string>();
  const [isSwiping, setIsSwiping] = useState(false);
  const childRefs = useRef<(React.RefObject<any>)[]>(
    Array(items.length).fill(null).map(() => React.createRef())
  );

  const updateIndex = useCallback((direction: string) => {
    const action = direction === "right" ? "like" : "skip";
    const item = items[currentIndex];
    if (item) {
      api.feedback(userId, item.item_id, action, item.url).catch(console.error);
      onSwiped?.(item, action);
    }
    setLastDirection(direction);
    setCurrentIndex((prev) => prev + 1);
  }, [currentIndex, items, userId, onSwiped]);

  const swiped = useCallback((direction: string, idx: number) => {
    if (isSwiping) return;
    setIsSwiping(true);
    try {
      updateIndex(direction);
    } finally {
      setTimeout(() => setIsSwiping(false), 500);
    }
  }, [isSwiping, updateIndex]);

  const outOfFrame = useCallback(() => {}, []);

  const swipe = useCallback((dir: string) => {
    const ref = childRefs.current[currentIndex];
    if (ref?.current) {
      ref.current.swipe(dir);
    }
  }, [currentIndex]);

  if (items.length === 0) {
    return <EmptyState icon="📭" message="Không có gợi ý nào. Hãy quay lại sau!" />;
  }

  if (currentIndex >= items.length) {
    return (
      <div className="flex flex-col items-center py-16">
        <EmptyState
          icon="🎉"
          message="Bạn đã xem hết các gợi ý trong ngày!"
          action="Xem lại"
        />
        <button
          onClick={() => setCurrentIndex(0)}
          className="mt-4 px-6 py-2.5 bg-primary text-white rounded-xl text-sm font-medium hover:bg-indigo-700 transition"
        >
          Xem lại
        </button>
      </div>
    );
  }

  return (
    <div className="flex flex-col items-center">
      <div className="relative w-full max-w-sm h-[24rem] md:h-[30rem]">
        {items.slice(currentIndex, currentIndex + 3).map((item, i) => {
          const idx = currentIndex + i;
          return (
            <TinderCard
              key={item.item_id}
              ref={childRefs.current[idx]}
              onSwipe={(dir) => swiped(dir, idx)}
              onCardLeftScreen={() => outOfFrame()}
              className="absolute w-full"
              preventSwipe={["up", "down"]}
            >
              <div className="rounded-2xl overflow-hidden shadow-xl border border-slate-200 bg-white">
                <ProductCard item={item} variant="swipe" showDealScore />
              </div>
            </TinderCard>
          );
        })}
      </div>

      {lastDirection && (
        <p className="mt-4 text-sm text-slate-400">
          {lastDirection === "right" ? "👍 Đã thích!" : "👎 Đã bỏ qua"}
        </p>
      )}

      <div className="flex gap-6 mt-6">
        <button
          onClick={() => swipe("left")}
          className="w-14 h-14 rounded-full bg-red-50 text-red-400 flex items-center justify-center text-2xl shadow-md hover:bg-red-100 hover:shadow-lg hover:scale-110 transition-all"
          aria-label="Bỏ qua"
        >
          ✕
        </button>
        <button
          onClick={() => swipe("right")}
          className="w-14 h-14 rounded-full bg-emerald-50 text-emerald-500 flex items-center justify-center text-2xl shadow-md hover:bg-emerald-100 hover:shadow-lg hover:scale-110 transition-all"
          aria-label="Thích"
        >
          ♥
        </button>
      </div>
    </div>
  );
}
