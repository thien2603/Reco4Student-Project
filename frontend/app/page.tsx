"use client";

import { useState, useEffect, useCallback } from "react";
import SearchBar from "@/components/SearchBar";
import ProductCard from "@/components/ProductCard";
import SectionTitle from "@/components/SectionTitle";
import SwipeDeck from "@/components/SwipeDeck";
import { SkeletonRow, EmptyState } from "@/components/Skeleton";
import { api, type HomeFeed } from "@/lib/api";

const USER_ID = "U00001";

function ScrollRow({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex gap-4 overflow-x-auto pb-2 scrollbar-hide -mx-4 px-4">
      {children}
    </div>
  );
}

export default function HomePage() {
  const [feed, setFeed] = useState<HomeFeed | null>(null);
  const [feedLoading, setFeedLoading] = useState(true);
  const [searchResults, setSearchResults] = useState<{ query: string; results: any[]; parsed: any } | null>(null);
  const [searchLoading, setSearchLoading] = useState(false);

  const loadFeed = useCallback(async () => {
    try {
      const data = await api.homeFeed(USER_ID);
      setFeed(data);
    } catch (e) {
      console.error("Failed to load feed", e);
    } finally {
      setFeedLoading(false);
    }
  }, []);

  useEffect(() => { loadFeed(); }, [loadFeed]);

  const handleSearch = async (query: string) => {
    setSearchLoading(true);
    setSearchResults(null);
    try {
      const result = await api.chat(query, USER_ID);
      setSearchResults({ query: result.query, results: result.results, parsed: result.parsed });
    } catch (e) {
      console.error("Search failed", e);
    } finally {
      setSearchLoading(false);
    }
  };

  return (
    <main className="max-w-7xl mx-auto px-4 py-6 space-y-10">
      {/* Hero */}
      <div className="text-center pt-4 pb-2">
        <h1 className="text-3xl md:text-4xl font-bold text-slate-900 mb-2 tracking-tight">
          Tìm đồ cũ <span className="text-primary">thông minh</span> hơn
        </h1>
        <p className="text-slate-400 mb-6 text-sm md:text-base">
          AI gợi ý sản phẩm second-hand phù hợp với nhu cầu của bạn
        </p>
        <SearchBar onSearch={handleSearch} />

        {searchLoading && (
          <div className="mt-4 text-slate-400 text-sm animate-pulse">🔍 Đang tìm kiếm...</div>
        )}

        {searchResults && !searchLoading && (
          <div className="mt-6 text-left max-w-3xl mx-auto">
            <p className="text-sm text-slate-500 mb-3">
              Tìm thấy <b className="text-slate-800">{searchResults.results.length}</b> kết quả cho &ldquo;{searchResults.query}&rdquo;
            </p>
            <div className="flex flex-wrap gap-1.5 mb-4">
              {searchResults.parsed.category && (
                <span className="px-2.5 py-1 bg-blue-50 text-blue-700 rounded-full text-xs font-medium">
                  📂 {searchResults.parsed.category}
                </span>
              )}
              {searchResults.parsed.budget && (
                <span className="px-2.5 py-1 bg-emerald-50 text-emerald-700 rounded-full text-xs font-medium">
                  💰 {(searchResults.parsed.budget / 1_000_000).toFixed(0)} triệu
                </span>
              )}
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3">
              {searchResults.results.map((item: any) => (
                <ProductCard key={item.item_id} item={item} showReasons showDealScore />
              ))}
            </div>
            {searchResults.results.length > 0 && (
              <div className="text-center mt-4">
                <button
                  onClick={() => setSearchResults(null)}
                  className="text-sm text-slate-400 hover:text-slate-600 underline transition"
                >
                  ✕ Đóng kết quả tìm kiếm
                </button>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Swipe Deck */}
      {feedLoading && (
        <section>
          <SectionTitle title="Gợi ý hôm nay" subtitle="Vuốt để khám phá" icon="🔥" />
          <div className="flex justify-center py-16">
            <div className="animate-pulse text-slate-400 text-sm">Đang tải gợi ý...</div>
          </div>
        </section>
      )}
      {!feedLoading && feed?.recommended && feed.recommended.length > 0 && (
        <section>
          <SectionTitle title="Gợi ý hôm nay" subtitle="Vuốt để khám phá" icon="🔥" />
          <SwipeDeck items={feed.recommended} userId={USER_ID} onSwiped={() => loadFeed()} />
        </section>
      )}

      {/* Dành cho bạn */}
      {feedLoading && <SkeletonRow count={4} />}
      {!feedLoading && feed?.recommended && feed.recommended.length > 0 && (
        <section>
          <SectionTitle title="Dành cho bạn" subtitle="Dựa trên sở thích của bạn" icon="⭐" />
          <ScrollRow>
            {feed.recommended.map((item) => (
              <div key={item.item_id} className="min-w-[240px] max-w-[240px] flex-shrink-0">
                <ProductCard item={item} showReasons showDealScore />
              </div>
            ))}
          </ScrollRow>
        </section>
      )}

      {/* Mới đăng */}
      {feedLoading && <SkeletonRow count={4} />}
      {!feedLoading && feed?.recently_added && feed.recently_added.length > 0 && (
        <section>
          <SectionTitle title="Mới đăng" subtitle="Sản phẩm mới nhất từ các nguồn" icon="🆕" />
          <ScrollRow>
            {feed.recently_added.map((item) => (
              <div key={item.item_id} className="min-w-[240px] max-w-[240px] flex-shrink-0">
                <ProductCard item={item} />
              </div>
            ))}
          </ScrollRow>
        </section>
      )}

      {/* Xu hướng */}
      {feedLoading && <SkeletonRow count={4} />}
      {!feedLoading && feed?.trending && feed.trending.length > 0 && (
        <section>
          <SectionTitle title="Xu hướng" subtitle="Sản phẩm đang được quan tâm" icon="📈" />
          <ScrollRow>
            {feed.trending.map((item) => (
              <div key={item.item_id} className="min-w-[240px] max-w-[240px] flex-shrink-0">
                <ProductCard item={item} />
              </div>
            ))}
          </ScrollRow>
        </section>
      )}

      {/* Gần bạn */}
      {feedLoading && <SkeletonRow count={4} />}
      {!feedLoading && feed?.nearby && feed.nearby.length > 0 && (
        <section>
          <SectionTitle title="Gần bạn" subtitle="Sản phẩm gần vị trí của bạn" icon="📍" />
          <ScrollRow>
            {feed.nearby.map((item) => (
              <div key={item.item_id} className="min-w-[240px] max-w-[240px] flex-shrink-0">
                <ProductCard item={item} />
              </div>
            ))}
          </ScrollRow>
        </section>
      )}

      {/* Empty state */}
      {!feedLoading && !feed && (
        <EmptyState icon="📭" message="Không thể tải dữ liệu. Vui lòng thử lại sau." action="Thử lại" />
      )}
    </main>
  );
}
