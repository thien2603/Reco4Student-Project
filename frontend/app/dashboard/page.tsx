"use client";

import { useState, useEffect } from "react";
import { api, type DashboardStats } from "@/lib/api";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid,
} from "recharts";

export default function DashboardPage() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.dashboardStats()
      .then((data) => { setStats(data); setLoading(false); })
      .catch((e) => { console.error(e); setLoading(false); });
  }, []);

  if (loading) return <div className="text-center py-20 text-slate-400">Đang tải...</div>;
  if (!stats) return <div className="text-center py-20 text-slate-400">Không thể tải dữ liệu</div>;

  const cards = [
    { label: "Tổng người dùng", value: stats.total_users, icon: "👥", color: "bg-blue-50 text-blue-700" },
    { label: "Tổng sản phẩm", value: stats.total_items, icon: "📦", color: "bg-emerald-50 text-emerald-700" },
    { label: "Lượt tương tác", value: stats.total_interactions, icon: "🖱️", color: "bg-purple-50 text-purple-700" },
    { label: "Lượt recommend", value: stats.total_recommendations, icon: "⭐", color: "bg-amber-50 text-amber-700" },
    { label: "Phản hồi", value: stats.total_feedback, icon: "💬", color: "bg-pink-50 text-pink-700" },
  ];

  const catData = stats.top_categories.map((c) => ({ name: c._id, count: c.count }));
  const eventData = stats.event_distribution.map((e) => ({ name: e._id, count: e.count }));
  const sourceData = stats.source_distribution.map((s) => ({ name: s._id, count: s.count }));

  return (
    <div className="max-w-7xl mx-auto px-4 py-6">
      <h1 className="text-2xl font-bold text-slate-900 mb-6 tracking-tight">📊 Dashboard quản trị</h1>

      {/* Stat cards */}
      <div className="grid grid-cols-1 sm:grid-cols-3 lg:grid-cols-5 gap-4 mb-8">
        {cards.map((card) => (
          <div key={card.label} className={`rounded-2xl p-5 ${card.color} shadow-sm border border-slate-100`}>
            <span className="text-3xl">{card.icon}</span>
            <p className="text-2xl font-bold mt-2">{card.value.toLocaleString()}</p>
            <p className="text-xs mt-1 opacity-80">{card.label}</p>
          </div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
        <div className="bg-white p-5 rounded-2xl shadow-sm border border-slate-200">
          <h3 className="font-semibold text-slate-800 mb-4">📂 Top danh mục</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={catData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="count" fill="#6366f1" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white p-5 rounded-2xl shadow-sm border border-slate-200">
          <h3 className="font-semibold text-slate-800 mb-4">🔄 Sự kiện người dùng</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={eventData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="count" fill="#10b981" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="bg-white p-5 rounded-2xl shadow-sm border border-slate-200">
          <h3 className="font-semibold text-slate-800 mb-4">🔗 Nguồn dữ liệu</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={sourceData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="name" tick={{ fontSize: 11 }} />
              <YAxis tick={{ fontSize: 11 }} />
              <Tooltip />
              <Bar dataKey="count" fill="#f59e0b" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
}
