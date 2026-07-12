"use client";
import { useEffect, useState } from "react";
import Sidebar from "@/components/Sidebar";
import { getChanges } from "@/lib/api";

export default function InboxPage() {
  const [cards, setCards] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getChanges().then(setCards).finally(() => setLoading(false));
  }, []);

  return (
    <div className="flex min-h-screen bg-background">
      <Sidebar />
      <main className="flex-1 p-8 overflow-y-auto">
        <div className="max-w-3xl">
          <div className="mb-8">
            <h1 className="text-2xl font-bold mb-1">What's New</h1>
            <p className="text-muted text-sm">Recent SEBI updates mapped to your compliance checklist.</p>
          </div>

          {loading ? (
            <div className="animate-pulse text-accent">Checking for updates...</div>
          ) : cards.length === 0 ? (
            <div className="text-muted bg-card/50 rounded-xl p-8 border border-border text-center">
              <p>You're all caught up! No recent regulatory changes.</p>
            </div>
          ) : (
            <div className="space-y-6">
              {cards.map((card, i) => (
                <div key={i} className="bg-card rounded-xl border border-border overflow-hidden">
                  {/* Card Header */}
                  <div className="bg-card-hover px-6 py-4 border-b border-border">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-xs font-semibold text-accent-light uppercase tracking-wider">
                        Regulatory Update
                      </span>
                      <span className="text-xs text-muted">
                        {new Date(card.issue_date).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric" })}
                      </span>
                    </div>
                    <h2 className="text-lg font-bold">{card.summary}</h2>
                    <p className="text-sm text-muted mt-1">{card.circular_title} ({card.circular_ref})</p>
                  </div>

                  {/* Changes List */}
                  <div className="p-6">
                    {card.changes.map((change, j) => (
                      <div key={j} className="mb-6 last:mb-0">
                        <div className="flex items-center gap-2 mb-2">
                          <span className={`text-xs px-2 py-0.5 rounded ${
                            change.change_type === "new" ? "bg-emerald-500/20 text-emerald-400" :
                            change.change_type === "changed" ? "bg-amber-500/20 text-amber-400" :
                            "bg-red-500/20 text-red-400"
                          }`}>
                            {change.change_type.toUpperCase()}
                          </span>
                          <span className="font-semibold">{change.title}</span>
                          <span className="text-xs text-muted ml-auto">{change.category.replace(/_/g, " ")}</span>
                        </div>

                        {change.change_type === "changed" ? (
                          <div className="space-y-2">
                            <div className="flex gap-3">
                              <span className="text-red-400 text-sm opacity-50 line-through shrink-0 w-8 text-right">Old</span>
                              <span className="text-sm text-muted">{change.old_plain_summary}</span>
                            </div>
                            <div className="flex gap-3">
                              <span className="text-emerald-400 text-sm shrink-0 w-8 text-right">New</span>
                              <span className="text-sm">{change.new_plain_summary}</span>
                            </div>
                          </div>
                        ) : change.change_type === "new" ? (
                          <p className="text-sm text-emerald-200">{change.new_plain_summary}</p>
                        ) : (
                          <p className="text-sm text-red-300 opacity-70 line-through">{change.old_plain_summary}</p>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
