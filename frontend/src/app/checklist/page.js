"use client";
import { useEffect, useState, Suspense } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import Sidebar from "@/components/Sidebar";
import { getChecklist, submitEvidence } from "@/lib/api";

const COLUMN_CONFIG = {
  overdue: { label: "Overdue", icon: "🔴", headerColor: "text-red-400" },
  todo: { label: "To Do", icon: "📋", headerColor: "text-blue-400" },
  evidence_uploaded: { label: "Evidence Uploaded", icon: "📎", headerColor: "text-amber-400" },
  verified: { label: "Verified", icon: "✅", headerColor: "text-emerald-400" },
};

const COLUMN_ORDER = ["overdue", "todo", "evidence_uploaded", "verified"];

function ChecklistContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const category = searchParams.get("category");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [selectedCard, setSelectedCard] = useState(null);
  const [evidenceText, setEvidenceText] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [verdict, setVerdict] = useState(null);
  const [showConfetti, setShowConfetti] = useState(false);

  const brokerId = typeof window !== "undefined" ? localStorage.getItem("saathi_broker_id") : null;

  const loadData = () => {
    if (!brokerId) return;
    setLoading(true);
    getChecklist(brokerId, category).then(setData).finally(() => setLoading(false));
  };

  useEffect(() => { loadData(); }, [brokerId, category]);

  const handleSubmitEvidence = async () => {
    if (!evidenceText.trim() || !selectedCard) return;
    setSubmitting(true);
    setVerdict(null);
    try {
      const result = await submitEvidence({
        obligation_id: selectedCard.id,
        broker_id: parseInt(brokerId),
        artifact_text: evidenceText,
      });
      setVerdict(result);
      if (result.confetti) {
        setShowConfetti(true);
        setTimeout(() => setShowConfetti(false), 2000);
      }
      // Reload checklist data
      setTimeout(loadData, 500);
    } catch (err) {
      setVerdict({ verdict: "error", reasoning: "Something went wrong. Please try again." });
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="flex min-h-screen">
        <Sidebar />
        <main className="flex-1 flex items-center justify-center">
          <div className="animate-pulse text-accent text-lg">Loading your checklist...</div>
        </main>
      </div>
    );
  }

  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <main className="flex-1 flex flex-col overflow-hidden">
        {/* Confetti */}
        {showConfetti && <ConfettiBurst />}

        {/* Header */}
        <div className="p-6 pb-3 flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">My Checklist</h1>
            <p className="text-muted text-sm mt-1">
              {category ? `Filtered: ${category.replace(/_/g, " ")}` : "All compliance obligations"}
              {data && ` • ${data.total} items`}
            </p>
          </div>
          {category && (
            <button
              onClick={() => router.push("/checklist")}
              className="text-sm text-accent-light hover:underline cursor-pointer"
            >
              Show all →
            </button>
          )}
        </div>

        {/* Trello-style board */}
        <div className="flex-1 overflow-x-auto p-6 pt-2">
          <div className="flex gap-4 min-w-max h-full">
            {COLUMN_ORDER.map((colKey) => {
              const config = COLUMN_CONFIG[colKey];
              const cards = data?.columns?.[colKey] || [];
              return (
                <div key={colKey} className="w-80 flex flex-col bg-card/50 rounded-xl border border-border">
                  <div className="p-4 pb-2 flex items-center gap-2 border-b border-border">
                    <span>{config.icon}</span>
                    <h3 className={`font-semibold text-sm ${config.headerColor}`}>
                      {config.label}
                    </h3>
                    <span className="ml-auto text-xs bg-border rounded-full px-2 py-0.5 text-muted">
                      {cards.length}
                    </span>
                  </div>
                  <div className="flex-1 overflow-y-auto p-3 flex flex-col gap-2">
                    {cards.length === 0 ? (
                      <p className="text-xs text-muted text-center py-8">Nothing here</p>
                    ) : (
                      cards.map((card) => (
                        <motion.button
                          key={card.id}
                          layoutId={`card-${card.id}`}
                          onClick={() => { setSelectedCard(card); setVerdict(null); setEvidenceText(""); }}
                          className="bg-card border border-border rounded-lg p-4 text-left hover:border-accent/50
                            transition-colors cursor-pointer"
                        >
                          <p className="text-sm font-medium mb-2">{card.plain_summary}</p>
                          <div className="flex items-center gap-2 flex-wrap">
                            {card.deadline && (
                              <span className={`text-xs px-2 py-0.5 rounded-full ${
                                card.is_overdue ? "bg-red-500/20 text-red-400" : "bg-accent/10 text-accent-light"
                              }`}>
                                Due {card.deadline}
                              </span>
                            )}
                            <span className="text-xs text-muted">{card.category?.replace(/_/g, " ")}</span>
                          </div>
                          {card.latest_evidence && (
                            <div className={`mt-2 text-xs px-2 py-1 rounded ${
                              card.latest_evidence.verdict === "pass" ? "bg-emerald-500/10 text-emerald-400" :
                              card.latest_evidence.verdict === "fail" ? "bg-red-500/10 text-red-400" :
                              "bg-amber-500/10 text-amber-400"
                            }`}>
                              {card.latest_evidence.verdict === "pass" ? "✓" : "✗"} {card.latest_evidence.reasoning}
                            </div>
                          )}
                        </motion.button>
                      ))
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </main>

      {/* Detail Drawer */}
      <AnimatePresence>
        {selectedCard && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setSelectedCard(null)}
              className="fixed inset-0 bg-black/40 z-40"
            />
            <motion.div
              initial={{ x: "100%" }}
              animate={{ x: 0 }}
              exit={{ x: "100%" }}
              transition={{ type: "spring", damping: 25, stiffness: 250 }}
              className="fixed right-0 top-0 bottom-0 w-[480px] bg-card border-l border-border z-50
                overflow-y-auto flex flex-col"
            >
              <div className="p-6 border-b border-border flex items-start justify-between">
                <div>
                  <h2 className="text-lg font-bold">{selectedCard.title}</h2>
                  <p className="text-muted text-sm mt-1">{selectedCard.clause_ref}</p>
                </div>
                <button onClick={() => setSelectedCard(null)} className="text-muted hover:text-foreground text-xl cursor-pointer">✕</button>
              </div>

              <div className="p-6 flex-1 flex flex-col gap-5">
                <div>
                  <h3 className="text-xs font-medium text-muted uppercase tracking-wider mb-2">Summary</h3>
                  <p className="text-sm">{selectedCard.plain_summary}</p>
                </div>
                <div>
                  <h3 className="text-xs font-medium text-muted uppercase tracking-wider mb-2">What to do</h3>
                  <p className="text-sm">{selectedCard.what_to_do}</p>
                </div>
                {selectedCard.evidence_needed?.length > 0 && (
                  <div>
                    <h3 className="text-xs font-medium text-muted uppercase tracking-wider mb-2">Evidence needed</h3>
                    <ul className="list-disc list-inside text-sm text-muted space-y-1">
                      {selectedCard.evidence_needed.map((e, i) => <li key={i}>{e}</li>)}
                    </ul>
                  </div>
                )}
                {selectedCard.penalty_note && (
                  <div className="bg-red-500/10 rounded-lg p-3 border border-red-500/20">
                    <h3 className="text-xs font-medium text-red-400 uppercase tracking-wider mb-1">If not done</h3>
                    <p className="text-sm text-red-300">{selectedCard.penalty_note}</p>
                  </div>
                )}
                <div className="flex gap-4 text-xs text-muted">
                  {selectedCard.deadline && <span>Deadline: {selectedCard.deadline}</span>}
                  <span>Frequency: {selectedCard.how_often}</span>
                </div>

                {/* Evidence submission */}
                <div className="mt-auto pt-4 border-t border-border">
                  <h3 className="text-sm font-semibold mb-3">Upload Evidence</h3>
                  <textarea
                    value={evidenceText}
                    onChange={(e) => setEvidenceText(e.target.value)}
                    placeholder="Paste your evidence here — logs, policies, confirmation documents..."
                    className="w-full bg-background border border-border rounded-lg p-3 text-sm min-h-[120px]
                      focus:outline-none focus:border-accent-light resize-none"
                  />
                  <button
                    onClick={handleSubmitEvidence}
                    disabled={submitting || !evidenceText.trim()}
                    className="mt-3 w-full bg-accent hover:bg-accent-light text-white font-medium py-2.5 rounded-lg
                      transition-colors disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
                  >
                    {submitting ? "Checking..." : "Submit for Review"}
                  </button>

                  {/* Verdict */}
                  {verdict && (
                    <motion.div
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      className={`mt-4 p-4 rounded-lg border ${
                        verdict.verdict === "pass" ? "bg-emerald-500/10 border-emerald-500/30" :
                        verdict.verdict === "partial" ? "bg-amber-500/10 border-amber-500/30" :
                        "bg-red-500/10 border-red-500/30"
                      }`}
                    >
                      <p className={`text-sm font-medium mb-1 ${
                        verdict.verdict === "pass" ? "text-emerald-400" :
                        verdict.verdict === "partial" ? "text-amber-400" :
                        "text-red-400"
                      }`}>
                        {verdict.verdict === "pass" ? "✓ Passed" :
                         verdict.verdict === "partial" ? "◐ Partially met" : "✗ Not sufficient"}
                      </p>
                      <p className="text-sm text-muted">{verdict.reasoning}</p>
                    </motion.div>
                  )}
                </div>
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </div>
  );
}

function ConfettiBurst() {
  return (
    <div className="confetti-canvas">
      {Array.from({ length: 50 }).map((_, i) => (
        <motion.div
          key={i}
          className="absolute w-2 h-2 rounded-full"
          style={{
            left: `${50 + (Math.random() - 0.5) * 40}%`,
            top: "40%",
            backgroundColor: ["#22c55e", "#6366f1", "#f59e0b", "#ef4444", "#818cf8"][i % 5],
          }}
          initial={{ y: 0, x: 0, opacity: 1, scale: 1 }}
          animate={{
            y: [0, -(100 + Math.random() * 200), 400 + Math.random() * 200],
            x: [(Math.random() - 0.5) * 300],
            opacity: [1, 1, 0],
            scale: [1, 1.5, 0.5],
            rotate: [0, Math.random() * 720],
          }}
          transition={{ duration: 1.5, ease: "easeOut" }}
        />
      ))}
    </div>
  );
}

export default function ChecklistPage() {
  return (
    <Suspense fallback={<div className="flex min-h-screen items-center justify-center"><div className="animate-pulse text-accent text-lg">Loading...</div></div>}>
      <ChecklistContent />
    </Suspense>
  );
}
