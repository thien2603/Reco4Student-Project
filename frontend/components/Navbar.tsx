"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";

function NavLink({ href, active, children }: { href: string; active: boolean; children: React.ReactNode }) {
  return (
    <Link
      href={href}
      className={`text-sm font-medium transition ${
        active ? "text-primary" : "text-slate-500 hover:text-primary"
      }`}
    >
      {children}
    </Link>
  );
}

export default function Navbar() {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <header className="sticky top-0 z-50 bg-white/80 backdrop-blur-md border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 h-14 md:h-16 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2 flex-shrink-0">
          <span className="text-xl md:text-2xl">♻️</span>
          <span className="text-base md:text-xl font-bold tracking-tight">
            <span className="text-primary">Reco</span>
            <span className="text-secondary">4Student</span>
          </span>
        </Link>

        <nav className="hidden md:flex items-center gap-6">
          <NavLink href="/" active={pathname === "/"}>Trang chủ</NavLink>
          <NavLink href="/dashboard" active={pathname === "/dashboard"}>Dashboard</NavLink>
        </nav>

        <button
          onClick={() => setMobileOpen(!mobileOpen)}
          className="md:hidden p-2 text-slate-500 hover:text-primary transition"
          aria-label="Menu"
        >
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            {mobileOpen ? (
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            ) : (
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
            )}
          </svg>
        </button>
      </div>

      {mobileOpen && (
        <div className="md:hidden border-t border-slate-200 bg-white px-4 py-3 flex flex-col gap-3">
          <NavLink href="/" active={pathname === "/"}>Trang chủ</NavLink>
          <NavLink href="/dashboard" active={pathname === "/dashboard"}>Dashboard</NavLink>
        </div>
      )}
    </header>
  );
}
