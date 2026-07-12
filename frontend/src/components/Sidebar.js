"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Home", icon: "🏠" },
  { href: "/inbox", label: "What's New", icon: "📬" },
  { href: "/checklist", label: "My Checklist", icon: "✅" },
  { href: "/receipts", label: "Receipts", icon: "🧾" },
  { href: "/inspector", label: "Ask the Inspector", icon: "💬" },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-60 bg-card border-r border-border flex flex-col min-h-screen shrink-0">
      <div className="p-5 border-b border-border">
        <h1 className="text-xl font-bold text-accent-light tracking-tight">
          🛡️ Saathi
        </h1>
        <p className="text-xs text-muted mt-1">Compliance Co-Pilot</p>
      </div>
      <nav className="flex-1 py-3">
        {NAV_ITEMS.map((item) => {
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`relative flex items-center gap-3 px-5 py-3 text-sm transition-colors
                ${active ? "text-accent-light bg-accent/10" : "text-muted hover:text-foreground hover:bg-card-hover"}`}
            >
              {active && (
                <motion.div
                  layoutId="sidebar-indicator"
                  className="absolute left-0 top-0 bottom-0 w-[3px] bg-accent-light rounded-r"
                  transition={{ type: "spring", stiffness: 350, damping: 30 }}
                />
              )}
              <span className="text-base">{item.icon}</span>
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>
      <div className="p-4 border-t border-border text-xs text-muted">
        <p>SEBI Stock Broker Corpus</p>
        <p className="mt-1 opacity-60">Master Circular 2025/90</p>
      </div>
    </aside>
  );
}
