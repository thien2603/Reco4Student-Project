"use client";

interface SectionTitleProps {
  title: string;
  subtitle?: string;
  icon?: string;
}

export default function SectionTitle({ title, subtitle, icon }: SectionTitleProps) {
  return (
    <div className="mb-4 flex items-end justify-between">
      <div className="flex items-center gap-2">
        {icon && <span className="text-xl">{icon}</span>}
        <div>
          <h2 className="text-xl font-semibold tracking-tight text-slate-900">{title}</h2>
          {subtitle && <p className="text-sm text-slate-500">{subtitle}</p>}
        </div>
      </div>
    </div>
  );
}
