"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import Sidebar from "@/components/Sidebar";
import { getReceipts, verifyReceipts, getReceiptDetail, API_BASE } from "@/lib/api";

export default function ReceiptsPage() {
  const router = useRouter();
  const [receipts, setReceipts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [verifying, setVerifying] = useState(false);
  const [verifyResult, setVerifyResult] = useState(null);
  const [selectedReceipt, setSelectedReceipt] = useState(null);

  const brokerId = typeof window !== "undefined" ? localStorage.getItem("saathi_broker_id") : null;

  useEffect(() => {
    if (!brokerId) { router.replace("/onboard"); return; }
    getReceipts(brokerId).then(setReceipts).finally(() => setLoading(false));
  }, [brokerId, router]);

  const handleVerify = async () => {
    setVerifying(true);
    setVerifyResult(null);
    try {
      const res = await verifyReceipts();
      setVerifyResult(res);
    } catch (err) {
      setVerifyResult({ valid: false, message: "Failed to connect to verification server." });
    } finally {
      setVerifying(false);
    }
  };

  const openQR = async (id) => {
    const detail = await getReceiptDetail(id);
    setSelectedReceipt(detail);
  };

  return (
    <div className="flex min-h-screen bg-background">
      <Sidebar />
      <main className="flex-1 p-8 overflow-y-auto">
        <div className="max-w-4xl mx-auto">
          {/* Header */}
          <div className="flex items-center justify-between mb-8">
            <div>
              <h1 className="text-2xl font-bold mb-1">Audit Trail</h1>
              <p className="text-muted text-sm">Cryptographically secured receipts for all compliance actions.</p>
            </div>
            <button
              onClick={handleVerify}
              disabled={verifying}
              className="bg-card hover:bg-card-hover border border-border px-5 py-2.5 rounded-lg
                text-sm font-medium transition-colors flex items-center gap-2 cursor-pointer disabled:opacity-50"
            >
              {verifying ? (
                <>
                  <div className="w-4 h-4 border-2 border-accent-light border-t-transparent rounded-full animate-spin" />
                  Verifying...
                </>
              ) : (
                <>
                  <span className="text-lg">🔍</span> Verify Integrity
                </>
              )}
            </button>
          </div>

          {/* Verification Result Banner */}
          <AnimatePresence>
            {verifyResult && (
              <motion.div
                initial={{ opacity: 0, y: -10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0 }}
                className={`mb-8 p-4 rounded-lg border flex items-center gap-4 ${
                  verifyResult.valid ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400" 
                                     : "bg-red-500/10 border-red-500/30 text-red-400"
                }`}
              >
                <span className="text-2xl">{verifyResult.valid ? "✅" : "❌"}</span>
                <div>
                  <p className="font-semibold">{verifyResult.valid ? "Chain is intact" : "Tampering Detected"}</p>
                  <p className="text-sm opacity-80">{verifyResult.message}</p>
                </div>
                <button onClick={() => setVerifyResult(null)} className="ml-auto text-xl opacity-60 hover:opacity-100 cursor-pointer">✕</button>
              </motion.div>
            )}
          </AnimatePresence>

          {/* Ledger Table */}
          <div className="bg-card border border-border rounded-xl overflow-hidden">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-muted uppercase bg-card-hover border-b border-border">
                <tr>
                  <th className="px-6 py-4 font-medium">Date & Time</th>
                  <th className="px-6 py-4 font-medium">Activity</th>
                  <th className="px-6 py-4 font-medium">Hash</th>
                  <th className="px-6 py-4 font-medium text-right">Action</th>
                </tr>
              </thead>
              <tbody>
                {loading ? (
                  <tr><td colSpan={4} className="px-6 py-8 text-center text-muted">Loading receipts...</td></tr>
                ) : receipts.length === 0 ? (
                  <tr><td colSpan={4} className="px-6 py-8 text-center text-muted">No receipts generated yet. Complete an item on your checklist.</td></tr>
                ) : (
                  receipts.map((receipt) => (
                    <tr key={receipt.id} className="border-b border-border/50 hover:bg-card-hover transition-colors">
                      <td className="px-6 py-4 whitespace-nowrap text-muted">
                        {new Date(receipt.timestamp).toLocaleString("en-US", { 
                          month: "short", day: "numeric", year: "numeric", hour: "numeric", minute: "2-digit"
                        })}
                      </td>
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-2">
                          <span className="text-emerald-400">✓</span>
                          <span>{receipt.summary}</span>
                        </div>
                      </td>
                      <td className="px-6 py-4 font-mono text-xs text-muted max-w-[200px] truncate" title={receipt.hash}>
                        {receipt.hash.substring(0, 16)}...
                      </td>
                      <td className="px-6 py-4 text-right">
                        <button
                          onClick={() => openQR(receipt.id)}
                          className="text-accent-light hover:underline text-xs cursor-pointer"
                        >
                          View Receipt
                        </button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      </main>

      {/* QR Modal */}
      <AnimatePresence>
        {selectedReceipt && (
          <div className="fixed inset-0 bg-black/60 z-50 flex items-center justify-center p-4">
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
              className="bg-card border border-border rounded-xl p-8 max-w-sm w-full relative"
            >
              <button 
                onClick={() => setSelectedReceipt(null)}
                className="absolute top-4 right-4 text-muted hover:text-foreground text-xl cursor-pointer"
              >✕</button>
              
              <div className="text-center mb-6">
                <h3 className="font-bold text-lg mb-1">Audit Receipt #{selectedReceipt.id}</h3>
                <p className="text-xs text-muted">
                  {new Date(selectedReceipt.timestamp).toLocaleString()}
                </p>
              </div>

              {selectedReceipt.qr_path ? (
                <div className="bg-white p-4 rounded-lg flex justify-center mb-6">
                  {/* eslint-disable-next-line @next/next/no-img-element */}
                  <img 
                    src={`${API_BASE}${selectedReceipt.qr_path}`} 
                    alt="Receipt QR Code"
                    className="w-48 h-48"
                  />
                </div>
              ) : (
                <div className="h-48 flex items-center justify-center text-muted text-sm border border-dashed border-border mb-6">
                  QR not generated
                </div>
              )}

              <div className="bg-background rounded-lg p-3 text-xs font-mono text-muted break-all">
                <span className="block text-foreground font-sans font-medium mb-1">Receipt Hash:</span>
                {selectedReceipt.hash}
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
}
