export function SkeletonCard() {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white overflow-hidden animate-pulse">
      <div className="h-36 md:h-48 bg-slate-200" />
      <div className="p-3 md:p-4 space-y-2.5">
        <div className="h-4 bg-slate-200 rounded w-3/4" />
        <div className="h-5 bg-slate-200 rounded w-1/3" />
        <div className="h-3 bg-slate-200 rounded w-1/2" />
        <div className="flex gap-1.5">
          <div className="h-5 bg-slate-200 rounded-full w-16" />
          <div className="h-5 bg-slate-200 rounded-full w-20" />
        </div>
      </div>
    </div>
  );
}

export function SkeletonRow({ count = 4 }: { count?: number }) {
  return (
    <div className="flex gap-4 overflow-x-auto pb-2 scrollbar-hide">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="min-w-[240px] max-w-[240px] flex-shrink-0">
          <SkeletonCard />
        </div>
      ))}
    </div>
  );
}

export function EmptyState({ icon, message, action }: { icon: string; message: string; action?: string }) {
  return (
    <div className="flex flex-col items-center justify-center py-16 text-center">
      <span className="text-4xl mb-3">{icon}</span>
      <p className="text-sm text-slate-400 max-w-xs">{message}</p>
      {action && (
        <button className="mt-4 px-5 py-2 bg-primary text-white rounded-xl text-sm font-medium hover:bg-primary-dark transition">
          {action}
        </button>
      )}
    </div>
  );
}
