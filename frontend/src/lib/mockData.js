/**
 * Mock data for Saathi frontend — used when the backend is unavailable.
 * Mirrors the exact response shapes that each page component expects.
 */

// ─── Onboarding ─────────────────────────────────────────────
export const MOCK_BROKER = {
  broker_id: 1,
  name: "Apex Securities Ltd",
};

// ─── Dashboard ──────────────────────────────────────────────
export const MOCK_DASHBOARD = {
  broker_name: "Apex Securities Ltd",
  compliance_score: 62,
  streak_days: 7,
  tiles: [
    {
      category: "algo_trading",
      label: "Algorithmic Trading",
      icon: "🤖",
      color: "red",
      status_line: "1 overdue obligation",
      total: 3,
      verified: 1,
      pending: 1,
      overdue: 1,
    },
    {
      category: "client_onboarding",
      label: "Client Onboarding (KYC)",
      icon: "📋",
      color: "green",
      status_line: "All obligations met",
      total: 4,
      verified: 4,
      pending: 0,
      overdue: 0,
    },
    {
      category: "risk_management",
      label: "Risk Management",
      icon: "🛡️",
      color: "yellow",
      status_line: "2 items pending evidence",
      total: 5,
      verified: 2,
      pending: 2,
      overdue: 1,
    },
    {
      category: "cyber_security",
      label: "Cyber Security",
      icon: "🔒",
      color: "green",
      status_line: "All obligations met",
      total: 3,
      verified: 3,
      pending: 0,
      overdue: 0,
    },
    {
      category: "investor_grievance",
      label: "Investor Grievance",
      icon: "📞",
      color: "yellow",
      status_line: "1 item pending",
      total: 2,
      verified: 1,
      pending: 1,
      overdue: 0,
    },
    {
      category: "reporting",
      label: "Exchange Reporting",
      icon: "📊",
      color: "green",
      status_line: "Monthly reports filed",
      total: 3,
      verified: 3,
      pending: 0,
      overdue: 0,
    },
  ],
};

// ─── Checklist ──────────────────────────────────────────────
export const MOCK_CHECKLIST = {
  total: 6,
  columns: {
    overdue: [
      {
        id: 2,
        title: "Algo-ID Registration",
        plain_summary:
          "Every algorithmic trading strategy must be registered with the exchange and assigned a unique Algo-ID before use.",
        clause_ref: "1.5 Full Enforcement",
        category: "algo_trading",
        what_to_do:
          "Submit algo details to the exchange and obtain an Algo-ID for each strategy.",
        how_often: "once",
        deadline: "2026-04-01",
        is_overdue: true,
        evidence_needed: [
          "Algo-ID registration confirmation from the exchange",
          "List of all registered algo strategies with their IDs",
        ],
        penalty_note:
          "Failure to register algo strategies may result in suspension of API trading access and penalties up to ₹1 crore per instance under SEBI Act.",
        latest_evidence: null,
      },
    ],
    todo: [
      {
        id: 3,
        title: "5-Year Audit Log Retention",
        plain_summary:
          "Maintain algorithmic trading audit logs for a minimum of 5 years.",
        clause_ref: "2. Audit Log Retention",
        category: "algo_trading",
        what_to_do:
          "Configure log retention policies for all API trading activities to 5 years.",
        how_often: "ongoing",
        deadline: null,
        is_overdue: false,
        evidence_needed: [
          "Screenshot of log retention configuration",
          "Storage policy document",
        ],
        penalty_note: null,
        latest_evidence: null,
      },
      {
        id: 4,
        title: "Quarterly Risk Assessment",
        plain_summary:
          "Conduct a quarterly internal risk assessment covering all trading operations and submit a report to the compliance officer.",
        clause_ref: "4.2 Periodic Risk Review",
        category: "risk_management",
        what_to_do:
          "Complete the risk assessment template, review with CRO, and file the report.",
        how_often: "quarterly",
        deadline: "2026-09-30",
        is_overdue: false,
        evidence_needed: [
          "Completed risk assessment report",
          "Sign-off from the Chief Risk Officer",
        ],
        penalty_note: null,
        latest_evidence: null,
      },
    ],
    evidence_uploaded: [
      {
        id: 5,
        title: "Grievance Redressal Mechanism",
        plain_summary:
          "Implement and document a grievance redressal mechanism accessible to all clients within 30 days of onboarding.",
        clause_ref: "7.1 Investor Complaints",
        category: "investor_grievance",
        what_to_do:
          "Set up a dedicated helpline and online portal; publish process on the website.",
        how_often: "ongoing",
        deadline: null,
        is_overdue: false,
        evidence_needed: [
          "Helpline setup confirmation",
          "Link to online grievance portal",
        ],
        penalty_note: null,
        latest_evidence: {
          verdict: "partial",
          reasoning:
            "Portal URL provided but helpline details are missing. Please resubmit with both.",
        },
      },
    ],
    verified: [
      {
        id: 1,
        title: "Static IP Whitelisting",
        plain_summary:
          "Restrict all API access to pre-registered static IP addresses using OAuth and 2FA.",
        clause_ref: "6.1.4 API Access Controls",
        category: "algo_trading",
        what_to_do:
          "Configure API gateway to only accept connections from whitelisted static IPs.",
        how_often: "ongoing",
        deadline: null,
        is_overdue: false,
        evidence_needed: [
          "API gateway config screenshot",
          "List of whitelisted IPs",
        ],
        penalty_note: null,
        latest_evidence: {
          verdict: "pass",
          reasoning:
            "Evidence confirms static IP whitelisting is in place with OAuth 2.0 and 2FA enabled for all API endpoints.",
        },
      },
      {
        id: 6,
        title: "Annual Cyber Audit",
        plain_summary:
          "Complete an annual cyber security audit by a CERT-In empanelled auditor and submit the report to SEBI.",
        clause_ref: "5.3 Annual Cyber Audit",
        category: "cyber_security",
        what_to_do:
          "Engage a CERT-In auditor, conduct the audit, and submit the signed report.",
        how_often: "annual",
        deadline: "2026-12-31",
        is_overdue: false,
        evidence_needed: [
          "Auditor engagement letter",
          "Final audit report with sign-off",
        ],
        penalty_note: null,
        latest_evidence: {
          verdict: "pass",
          reasoning:
            "CERT-In audit report for FY 2025-26 reviewed and verified. All critical findings remediated.",
        },
      },
    ],
  },
};

// ─── Inbox (What Changed) ───────────────────────────────────
export const MOCK_CHANGES = [
  {
    summary: "Algo Trading Framework — New Phased Implementation Milestones",
    circular_title:
      "Algo Trading Framework — Phased Implementation Milestones",
    circular_ref: "SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/167",
    issue_date: "2025-08-27",
    changes: [
      {
        title: "Algo-ID Registration Deadline",
        change_type: "changed",
        category: "algo_trading",
        old_plain_summary:
          "Broker must register algo strategies with exchanges. No specific enforcement deadline was set.",
        new_plain_summary:
          "All algo strategies must be registered with exchanges by April 1, 2026. Non-compliance will result in API access suspension.",
      },
      {
        title: "5-Year Audit Log Retention",
        change_type: "new",
        category: "algo_trading",
        old_plain_summary: null,
        new_plain_summary:
          "Maintain algorithmic trading audit logs for a minimum of 5 years, effective August 27, 2025.",
      },
    ],
  },
  {
    summary: "Enhanced KYC Requirements for Digital Onboarding",
    circular_title:
      "Master Circular for Stock Brokers — Supplementary Guidelines",
    circular_ref: "SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/201",
    issue_date: "2025-09-15",
    changes: [
      {
        title: "Video KYC for HNI Clients",
        change_type: "new",
        category: "client_onboarding",
        old_plain_summary: null,
        new_plain_summary:
          "All clients with an account value above ₹50 lakh must complete Video KYC in addition to standard e-KYC, effective January 1, 2026.",
      },
      {
        title: "Aadhaar-PAN Linking Verification",
        change_type: "changed",
        category: "client_onboarding",
        old_plain_summary:
          "Brokers must verify PAN details with the IT department database at onboarding.",
        new_plain_summary:
          "Brokers must verify both PAN and Aadhaar linkage via UIDAI API at onboarding and re-verify annually for all active accounts.",
      },
    ],
  },
];

// ─── Receipts ───────────────────────────────────────────────
export const MOCK_RECEIPTS = [
  {
    id: 1,
    timestamp: "2026-03-15T14:30:00",
    summary: "Verified: Static IP whitelisting and OAuth authentication",
    hash: "a3f8c7d2e1b09465f87321ade6c5b94f0e38d71c2a4b6059e8c3d2f1a07b9e84",
  },
  {
    id: 2,
    timestamp: "2026-03-10T09:15:00",
    summary: "Verified: Annual CERT-In cyber security audit FY 2025-26",
    hash: "b7e2d19c0fa38456e21b73c9d84a6f5e1203b7d8c9e4f5a6b7c8d9e0f1a2b3c4",
  },
  {
    id: 3,
    timestamp: "2026-02-28T16:45:00",
    summary: "Evidence uploaded: Grievance redressal portal (partial match)",
    hash: "c4d5e6f7a8b9c0d1e2f3a4b5c6d7e8f9a0b1c2d3e4f5a6b7c8d9e0f1a2b3c4d5",
  },
];

export const MOCK_RECEIPT_DETAIL = {
  id: 1,
  timestamp: "2026-03-15T14:30:00",
  hash: "a3f8c7d2e1b09465f87321ade6c5b94f0e38d71c2a4b6059e8c3d2f1a07b9e84",
  qr_path: null,
};

export const MOCK_VERIFY_RESULT = {
  valid: true,
  message:
    "All 3 receipts verified. SHA-256 hash chain is intact — no tampering detected.",
};

// ─── Inspector ──────────────────────────────────────────────
export const MOCK_ASK_RESPONSE = {
  answer:
    "Based on SEBI circular SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/0000013, clause 6.1.4:\n\n" +
    "All API access for algorithmic trading must be restricted to **pre-registered static IP addresses**. " +
    "You must implement OAuth 2.0 authentication with mandatory two-factor authentication (2FA) for every API session.\n\n" +
    "Additionally, per the August 2025 amendment (CIR/2025/167), every algorithm must be registered with a unique " +
    "Algo-ID before April 1, 2026. Failure to comply may result in suspension of API trading access.",
};

export const MOCK_QUIZ = {
  obligation_id: 2,
  question:
    "Your brokerage offers an algorithmic trading platform. A client wants to deploy a new momentum-based trading strategy " +
    "through your API. What must happen before this algorithm can go live on the exchange?",
  expected_answer:
    "The algorithm must be registered with the exchange and assigned a unique Algo-ID before it can be used for live trading.",
  clause_ref: "1.5 Full Enforcement",
};

export const MOCK_GRADE_PASS = {
  verdict: "pass",
  explanation:
    "Correct! Under clause 1.5 of SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/167, every algorithmic trading strategy " +
    "must be registered with the exchange and assigned a unique Algo-ID before deployment. The deadline for compliance is April 1, 2026.",
};

export const MOCK_GRADE_FAIL = {
  verdict: "fail",
  explanation:
    "Not quite. While risk review is important, the specific requirement under clause 1.5 is that every algorithm " +
    "must be registered with the exchange and assigned a unique Algo-ID before going live. Simply reviewing the strategy internally is not sufficient.",
};
