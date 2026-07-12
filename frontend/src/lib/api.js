/**
 * API client for Saathi backend.
 * All fetch calls to FastAPI go through here.
 *
 * Set USE_MOCK = true to force mock data (useful for demos without a backend).
 * When USE_MOCK is false, the client will try the real backend and fall back
 * to mock data only if the request fails (e.g. backend is down).
 */

import {
  MOCK_BROKER,
  MOCK_DASHBOARD,
  MOCK_CHECKLIST,
  MOCK_CHANGES,
  MOCK_RECEIPTS,
  MOCK_RECEIPT_DETAIL,
  MOCK_VERIFY_RESULT,
  MOCK_ASK_RESPONSE,
  MOCK_QUIZ,
  MOCK_GRADE_PASS,
  MOCK_GRADE_FAIL,
} from "./mockData";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

/**
 * ── FORCE MOCK MODE ──
 * Set to true to always use mock data (backend not needed).
 * Set to false to try the real backend first with mock fallback.
 */
const USE_MOCK = true;

async function apiFetch(path, options = {}) {
  const url = `${API_BASE}${path}`;
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(`API error ${res.status}: ${text}`);
  }
  return res.json();
}

/**
 * Helper: resolve to mock data immediately in mock mode,
 * otherwise try the real API and fall back to mock on error.
 */
async function withMockFallback(apiFn, mockValue) {
  const resolveMock = async () => {
    // Simulate a tiny delay so loading states render naturally
    await new Promise((r) => setTimeout(r, 300));
    return typeof mockValue === "function" ? mockValue() : mockValue;
  };

  if (USE_MOCK) return resolveMock();

  try {
    return await apiFn();
  } catch {
    console.warn("[Saathi] Backend unreachable — using mock data");
    return resolveMock();
  }
}

// ─── Onboarding ─────────────────────────────────────────────
export function onboardBroker(data) {
  return withMockFallback(
    () =>
      apiFetch("/broker/onboard", {
        method: "POST",
        body: JSON.stringify(data),
      }),
    MOCK_BROKER
  );
}

// ─── Dashboard ──────────────────────────────────────────────
export function getDashboard(brokerId) {
  return withMockFallback(
    () => apiFetch(`/broker/${brokerId}/dashboard`),
    MOCK_DASHBOARD
  );
}

// ─── Checklist ──────────────────────────────────────────────
export function getChecklist(brokerId, category = null) {
  const params = category ? `?category=${category}` : "";
  return withMockFallback(
    () => apiFetch(`/broker/${brokerId}/checklist${params}`),
    () => {
      if (!category) return MOCK_CHECKLIST;
      // Filter columns to only include cards matching the category
      const filtered = {};
      for (const [col, cards] of Object.entries(MOCK_CHECKLIST.columns)) {
        filtered[col] = cards.filter((c) => c.category === category);
      }
      const total = Object.values(filtered).reduce(
        (sum, arr) => sum + arr.length,
        0
      );
      return { total, columns: filtered };
    }
  );
}

// ─── Evidence ───────────────────────────────────────────────
export function submitEvidence(data) {
  return withMockFallback(
    () =>
      apiFetch("/evidence", {
        method: "POST",
        body: JSON.stringify(data),
      }),
    () => {
      // Simulate pass/fail based on evidence length
      const text = data.artifact_text || "";
      if (text.length > 60) {
        return {
          verdict: "pass",
          reasoning:
            "Evidence has been reviewed and meets the compliance requirement. All criteria satisfied.",
          confetti: true,
        };
      }
      return {
        verdict: "fail",
        reasoning:
          "The evidence provided is insufficient. Please provide more detailed documentation — include dates, reference numbers, and confirmation from the relevant authority.",
        confetti: false,
      };
    }
  );
}

// ─── Receipts ───────────────────────────────────────────────
export function getReceipts(brokerId) {
  return withMockFallback(
    () => apiFetch(`/broker/${brokerId}/receipts`),
    MOCK_RECEIPTS
  );
}

export function verifyReceipts() {
  return withMockFallback(
    () =>
      apiFetch("/receipts/verify", {
        method: "POST",
        body: JSON.stringify({}),
      }),
    MOCK_VERIFY_RESULT
  );
}

export function getReceiptDetail(receiptId) {
  return withMockFallback(
    () => apiFetch(`/receipts/${receiptId}/detail`),
    { ...MOCK_RECEIPT_DETAIL, id: receiptId }
  );
}

// ─── Inbox (What Changed) ───────────────────────────────────
export function getChanges() {
  return withMockFallback(
    () => apiFetch("/circulars/changes"),
    MOCK_CHANGES
  );
}

// ─── Inspector ──────────────────────────────────────────────
export function askInspector(brokerId, question) {
  return withMockFallback(
    () =>
      apiFetch("/inspector/ask", {
        method: "POST",
        body: JSON.stringify({ broker_id: brokerId, question }),
      }),
    MOCK_ASK_RESPONSE
  );
}

export function getQuiz(brokerId) {
  return withMockFallback(
    () =>
      apiFetch("/inspector/quiz", {
        method: "POST",
        body: JSON.stringify({ broker_id: brokerId }),
      }),
    MOCK_QUIZ
  );
}

export function gradeQuiz(data) {
  return withMockFallback(
    () =>
      apiFetch("/inspector/grade", {
        method: "POST",
        body: JSON.stringify(data),
      }),
    () => {
      // Simple heuristic: if user mentions "Algo-ID" or "register", pass
      const ans = (data.user_answer || "").toLowerCase();
      if (
        ans.includes("algo") ||
        ans.includes("register") ||
        ans.includes("id")
      ) {
        return MOCK_GRADE_PASS;
      }
      return MOCK_GRADE_FAIL;
    }
  );
}

export { API_BASE };
