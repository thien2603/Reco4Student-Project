"use client";

import { usePathname } from "next/navigation";
import Navbar from "./Navbar";
import AIChat from "./AIChat";

export default function LayoutWrapper({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const isDashboard = pathname === "/dashboard";

  return (
    <>
      <Navbar />
      <main className="flex-1">{children}</main>
      <footer className="border-t border-slate-200 bg-white py-6 mt-12">
        <div className="max-w-7xl mx-auto px-4 text-center text-slate-400 text-sm">
          © 2026 <span className="text-primary">Reco</span><span className="text-secondary">4Student</span> – Gợi ý đồ cũ thông minh cho sinh viên
        </div>
      </footer>
      {!isDashboard && <AIChat />}
    </>
  );
}
