"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import Sidebar from "@/components/Sidebar";
import { getDashboard } from "@/lib/api";

const COLOR_MAP = {
  green: { bg: "bg-emerald-500/15", border: "border-emerald-500/30", dot: "bg-emerald-400", text: "text-emerald-400" },
  yellow: { bg: "bg-amber-500/15", border: "border-amber-500/30", dot: "bg-amber-400", text: "text-amber-400" },
  red: { bg: "bg-red-500/15", border: "border-red-500/30", dot: "bg-red-400", text: "text-red-400" },
};

export default function DashboardPage() {
  const router = useRouter();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const brokerId = localStorage.getItem("saathi_broker_id");
    if (!brokerId) { router.replace("/onboard"); return; }
    getDashboard(brokerId).then(setData).finally(() => setLoading(false));
  }, [router]);

  if (loading) return <LoadingScreen />;
  if (!data) return <div className="p-8 text-muted">Could not load dashboard.</div>;

  const scoreColor = data.compliance_score >= 80 ? "text-emerald-400" : data.compliance_score >= 50 ? "text-amber-400" : "text-red-400";

  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <main className="flex-1 p-8 overflow-auto">
        {/* Header */}
        <div className="flex items-start justify-between mb-8">
          <div>
            <h1 className="text-2xl font-bold mb-1">Welcome back</h1>
            <p className="text-muted text-sm">{data.broker_name} • Compliance Dashboard</p>
          </div>
          <div className="flex items-center gap-6">
            {/* Streak */}
            <div className="flex items-center gap-2 bg-card rounded-xl px-4 py-3 border border-border">
              <span className="text-2xl">🔥</span>
              <div>
                <p className="text-lg font-bold">{data.streak_days}</p>
                <p className="text-[10px] text-muted uppercase tracking-wider">Day streak</p>
              </div>
            </div>
            {/* Score */}
            <div className="flex items-center gap-2 bg-card rounded-xl px-4 py-3 border border-border">
              <div>
                <p className={`text-3xl font-bold ${scoreColor}`}>{data.compliance_score}</p>
                <p className="text-[10px] text-muted uppercase tracking-wider">Compliance Score</p>
              </div>
            </div>
          </div>
        </div>

        {/* Category tiles — 2×3 grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {data.tiles.map((tile, i) => {
            const colors = COLOR_MAP[tile.color] || COLOR_MAP.green;
            return (
              <motion.button
                key={tile.category}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.06 }}
                onClick={() => router.push(`/checklist?category=${tile.category}`)}
                className={`${colors.bg} ${colors.border} border rounded-2xl p-6 text-left
                  hover:scale-[1.02] transition-transform duration-200 cursor-pointer`}
              >
                <div className="flex items-center justify-between mb-3">
                  <span className="text-2xl">{tile.icon}</span>
                  <span className={`w-3 h-3 rounded-full ${colors.dot}`} />
                </div>
                <h3 className="font-semibold text-base mb-1">{tile.label}</h3>
                <p className={`text-sm ${colors.text}`}>{tile.status_line}</p>
                {tile.total > 0 && (
                  <div className="mt-3 flex gap-3 text-xs text-muted">
                    <span>✓ {tile.verified}</span>
                    <span>⏳ {tile.pending}</span>
                    {tile.overdue > 0 && <span className="text-red-400">⚠ {tile.overdue}</span>}
                  </div>
                )}
              </motion.button>
            );
          })}
        </div>
      </main>
    </div>
  );
}

function LoadingScreen() {
  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <main className="flex-1 flex items-center justify-center">
        <div className="animate-pulse text-accent text-lg">Loading dashboard...</div>
      </main>
    </div>
  );
}
