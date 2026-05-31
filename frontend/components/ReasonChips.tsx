export default function ReasonChips({ reasons }: { reasons: string[] }) {
  const chips: { label: string; color: string }[] = reasons.map((r) => {
    if (r.includes("sở thích")) return { label: r, color: "bg-purple-100 text-purple-700" };
    if (r.includes("tương tự")) return { label: r, color: "bg-blue-100 text-blue-700" };
    if (r.includes("mới đăng")) return { label: r, color: "bg-emerald-100 text-emerald-700" };
    if (r.includes("Giá phù hợp")) return { label: r, color: "bg-amber-100 text-amber-700" };
    if (r.includes("đa dạng")) return { label: r, color: "bg-pink-100 text-pink-700" };
    if (r.includes("AI")) return { label: r, color: "bg-indigo-100 text-indigo-700" };
    return { label: r, color: "bg-slate-100 text-slate-600" };
  });

  return (
    <div className="flex flex-wrap gap-1.5">
      {chips.map((c, i) => (
        <span key={i} className={`px-2 py-0.5 rounded-full text-[11px] font-medium ${c.color}`}>
          {c.label}
        </span>
      ))}
    </div>
  );
}
