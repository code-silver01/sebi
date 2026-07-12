# Saathi — SEBI Compliance Co-Pilot

Saathi is a compliance co-pilot that turns SEBI circulars into a plain-English checklist a stockbroker's compliance team can actually use, with zero learning curve.

## Project Details
- **Intermediary Category:** Stock Brokers (including Qualified Stock Brokers)
- **Regulatory Corpus:** SEBI Master Circulars for Stock Brokers (specifically focusing on technology and algo-trading)
- **Concrete Scenario Demonstrated:** Algorithmic trading compliance lifecycle, based on SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/0000013 and Master Circular 2025/90.

## Tech Stack
- **Backend:** FastAPI, Python, SQLite (SQLModel)
- **Frontend:** Next.js 14, TailwindCSS, Framer Motion
- **AI / LLM:** Gemini API (`gemini-2.5-flash`) used for extraction, evaluation, diffing, and chat.
- **Audit Trail:** Custom SHA-256 hash chain and Python `qrcode`.

## Setup Instructions

1. **Clone the repo & configure API key:**
   ```bash
   cd sebi/backend
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

2. **Run Backend & Seed Data:**
   ```bash
   cd sebi/backend
   pip install -r requirements.txt
   
   # This will call the Gemini API to ingest the SEBI circulars and seed the database
   python seed_data.py
   
   # Start the FastAPI server
   uvicorn app.main:app --reload
   ```

3. **Run Frontend:**
   ```bash
   cd sebi/frontend
   npm install
   npm run dev
   ```

4. **Open in browser:**
   Navigate to `http://localhost:3000`

---

## The Demo Script (Hackathon Walkthrough)

### 1. The Onboarding (Zero Learning Curve)
- Open `http://localhost:3000`. You'll see the onboarding wizard.
- Click **Stockbroker**.
- Select **1,000 to 50,000** clients.
- Select **Yes** for algo trading.
- *Why it matters:* Notice there are no free-text fields. It instantly builds a personalized checklist.

### 2. Inbox ("What Changed")
- Click **What's New** in the sidebar.
- Show the card from the Aug 2025 amendment.
- *Why it matters:* There's no diff visualization or legalese. Just simple "Old → New" plain English sentences.

### 3. My Checklist (Trello-style)
- Click **My Checklist** in the sidebar.
- Look at the **Overdue** column. Because the demo date simulates missing the April 2026 deadline for Algo-ID registration, this card correctly shows as overdue.
- Click the card to open the detail drawer. See the exact clause reference and what needs to be done.

### 4. Evidence Upload (Auto-Check)
- In the detail drawer for the overdue Algo-ID card, upload something partial or wrong (e.g., "I emailed the exchange yesterday asking for the form.")
- Click **Submit for Review**.
- *Result:* Show the **FAIL** verdict. The AI explains exactly why it fails in plain English.
- Now, upload the "correct" evidence: `Approved Algo-ID: ALG-2026-9912. Registration completed with NSE on March 15, 2026.`
- *Result:* **PASS** verdict. Confetti bursts! The card automatically moves to the Verified column.

### 5. Audit Trail & Receipts
- Click **Receipts** in the sidebar.
- The action you just took generated a cryptographically secure receipt (SHA-256 hash chain).
- Click **View Receipt** to scan the QR code.
- Click the **Verify Integrity** button at the top.
- *Why it matters:* It recalculates the entire hash chain to prove nothing was tampered with, presented simply as a green checkmark.

### 6. Dashboard (Home Screen)
- Click **Home** in the sidebar.
- Notice the **Algo Trading** tile has flipped from Red to Green (or Yellow) now that you verified the overdue item.
- The **Compliance Score** ticked up.

### 7. Ask the Inspector (Quiz Loop)
- Click **Ask the Inspector** in the sidebar.
- Click **Quiz Me 🎯**.
- The bot will generate a scenario question based strictly on the ingested SEBI rules.
- Type an answer (right or wrong) and see how it grades you, always citing the real clause.