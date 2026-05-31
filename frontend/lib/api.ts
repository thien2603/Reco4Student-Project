const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface Item {
  item_id: string;
  title: string;
  price: number | string;
  url: string;
  images: string[];
  location: string;
  category: string;
  source: string;
  condition?: string;
  date_posted?: string;
  description?: string;
}

export interface Recommendation extends Item {
  rank: number;
  semanticScore: number;
  collaborativeScore: number;
  freshnessScore: number;
  priceFitScore: number;
  final_score: number;
  deal_score: number;
  sustainability?: { co2_saved_kg: number; message: string };
  reasons: string[];
}

export interface HomeFeed {
  recently_added: Item[];
  trending: Item[];
  nearby: Item[];
  recommended: Recommendation[];
}

export interface ChatResult {
  query: string;
  message: string;
  parsed: { category: string | null; budget: number | null; persona: string | null };
  context: { category: string | null; budget: number | null; location: string | null; persona?: string | null };
  results: Recommendation[];
}

export interface DashboardStats {
  total_items: number;
  total_users: number;
  total_interactions: number;
  total_recommendations: number;
  total_feedback: number;
  top_categories: { _id: string; count: number }[];
  event_distribution: { _id: string; count: number }[];
  source_distribution: { _id: string; count: number }[];
}

async function fetchAPI<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) throw new Error(`API error: ${res.status}`);
  return res.json();
}

export const api = {
  health: () => fetchAPI<{ status: string }>("/health"),

  homeFeed: (userId?: string) =>
    fetchAPI<HomeFeed>(`/home-feed${userId ? `?user_id=${userId}` : ""}`),

  recommend: (userId: string, topN = 10) =>
    fetchAPI<{ user_id: string; recommendations: Recommendation[] }>(
      `/recommend/${userId}?top_n=${topN}`
    ),

  chat: (query: string, userId?: string, context?: Record<string, unknown>) =>
    fetchAPI<ChatResult>("/chat", {
      method: "POST",
      body: JSON.stringify({ query, user_id: userId, context }),
    }),

  feedback: (userId: string, itemId: string, action: string, itemUrl?: string) =>
    fetchAPI<{ status: string }>("/feedback", {
      method: "POST",
      body: JSON.stringify({ user_id: userId, item_id: itemId, action, item_url: itemUrl }),
    }),

  getItem: (itemId: string) => fetchAPI<Item & { description?: string }>(`/item/${itemId}`),

  dashboardStats: () => fetchAPI<DashboardStats>("/dashboard/stats"),
};
