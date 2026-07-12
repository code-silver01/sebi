"""
Seed data script for Saathi demo.

Ingests real SEBI circular excerpts (via Gemini), creates the demo broker,
and submits partial evidence to create a realistic demo state.

Regulatory Corpus: SEBI Master Circulars for Stock Brokers
Concrete Scenario: Algo Trading compliance lifecycle

Circulars ingested:
  1. SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/90 (17 Jun 2025) — Master circular
  2. SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/0000013 (4 Feb 2025) — Algo trading framework
  3. Extension circular (~27 Aug 2025) — Phased milestones for algo compliance

Usage:
  cd backend
  python seed_data.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from sqlmodel import Session
from app.database import create_db_and_tables, engine
from app.models import Broker, Evidence, Obligation
from app.routers.circulars import ingest_circular, ingest_amendment
from datetime import datetime

# ─── Circular texts (realistic excerpts from actual SEBI circulars) ──────

MASTER_CIRCULAR_TEXT = """
SECURITIES AND EXCHANGE BOARD OF INDIA
MASTER CIRCULAR FOR STOCK BROKERS
Circular No.: SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/90
Date: June 17, 2025

This Master Circular consolidates all existing circulars, guidelines, and directions 
issued to Stock Brokers. It covers 10 thematic areas and supersedes all previous 
individual circulars on these subjects effective June 10, 2025.

CHAPTER 3: CLIENT DEALINGS — KYC, NOMINATION, AND MARGIN

3.1 Know Your Client (KYC)
Stock brokers shall carry out KYC of all clients as per the Prevention of Money 
Laundering Act, 2002 and SEBI KYC Registration Agency (KRA) regulations. 
In-Person Verification (IPV) is mandatory for all new accounts. 
All KYC records must be uploaded to the KRA within 10 working days of account opening.

3.2 Demat Debit and Pledge Instruction (DDPI)
Stock brokers shall obtain DDPI from clients for settlement-related debit transactions 
instead of Power of Attorney (PoA). PoA shall not be used for settlement of trades. 
DDPI must be obtained as a separate document and not clubbed with account opening forms.

3.3 Margin Requirements
Stock brokers shall collect upfront margins from clients before allowing them to trade. 
Real-time monitoring of margin adequacy must be implemented. Short-collection of margins 
shall result in penalty as per exchange circulars. Margin shortfall reporting must be 
done on T+1 basis.

CHAPTER 5: SUPERVISION AND SYSTEM AUDIT

5.1 Annual System Audit
Every stock broker shall conduct an annual system audit by a CERT-In empaneled auditor. 
The audit shall cover: trading systems, risk management systems, internet-based trading 
(IBT) platforms, cybersecurity framework compliance, and disaster recovery/business 
continuity arrangements. The audit report must be submitted to the exchange within 
3 months of the financial year end (i.e., by June 30 each year).

5.2 Internal Audit
Stock brokers handling client funds exceeding Rs. 100 crore shall conduct half-yearly 
internal audits. The audit must cover client fund segregation, margin collection 
compliance, and operational risk management.

CHAPTER 6: TECHNOLOGY — ALGORITHMIC TRADING AND CYBERSECURITY

6.1 Algorithmic Trading
6.1.1 Definition: Any order generated using automated execution logic, whether through 
APIs, Direct Market Access (DMA), or co-location facilities, constitutes algorithmic trading.

6.1.2 Broker Responsibility: Stock brokers offering API-based trading or algorithmic 
trading facilities act as the principal. They bear full responsibility for all orders 
generated through their systems, whether by the broker's own algorithms or by 
third-party algo providers using the broker's API.

6.1.3 Algo Registration: Every algorithmic strategy must be registered with the stock 
exchange and assigned a unique Algo-ID before any orders can be placed. The broker must 
tag every algorithmic order with the assigned Algo-ID.

6.1.4 API Access Controls:
(a) Static IP whitelisting: All API access must be restricted to pre-registered static 
IP addresses.
(b) OAuth authentication: Only OAuth (Open Authentication) is permitted for API access. 
Legacy authentication methods are discontinued.
(c) Two-Factor Authentication (2FA): Mandatory for all API-based access.

6.1.5 Order-Per-Second (OPS) Threshold: If a client's API usage exceeds 10 orders per 
second, the activity is classified as algorithmic trading regardless of whether the 
client considers it manual. The algo registration requirements apply.

6.2 Cybersecurity Framework (CSCRF)
Stock brokers shall implement the SEBI Cyber Security and Cyber Resilience Framework. 
This includes: SOC (Security Operations Center) monitoring, vulnerability assessments 
at least quarterly, incident reporting to CERT-In within 6 hours, and annual 
cybersecurity audits. All brokers must maintain a 5-year retention policy for 
cybersecurity audit logs.

CHAPTER 8: INVESTOR GRIEVANCE REDRESSAL

8.1 SCORES Platform
Stock brokers shall register on the SEBI Complaints Redress System (SCORES) platform 
and resolve all investor grievances within 15 working days of receipt. Failure to resolve 
within the stipulated time may result in regulatory action including restriction on 
onboarding new clients.

8.2 Grievance Redressal Mechanism
Every stock broker shall designate a Compliance Officer as the Grievance Redressal 
Officer. Monthly reports of grievances received and resolved must be submitted to the 
exchange. The broker must display the grievance filing procedure prominently on their 
website and trading platform.
"""

ALGO_TRADING_CIRCULAR_TEXT = """
SECURITIES AND EXCHANGE BOARD OF INDIA
Circular No.: SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/0000013
Date: February 4, 2025
Subject: Safer participation of retail investors in Algorithmic Trading

1. Background
SEBI has received representations regarding the need to regulate algorithmic trading 
by retail investors through stock broker APIs. This circular establishes a comprehensive 
framework for algo trading.

2. Key Provisions

2.1 Broker as Principal
Stock brokers providing API access for algorithmic trading shall act as the principal 
for all algo orders. Any third-party algo provider operating through the broker's 
API acts as the broker's agent. The broker is fully responsible for compliance, risk 
management, and investor protection related to these algorithms.

2.2 Mandatory Registration Before Trading
No algorithm shall be deployed for live trading without prior registration with the 
stock exchange. Each algorithm must be assigned a unique Algo-ID. All orders generated 
by the algorithm must carry this Algo-ID tag for surveillance and audit purposes.
Effective date: April 1, 2026 — after this date, any order placed through an API 
without a valid Algo-ID will be rejected by the exchange.

2.3 Empanelment of Algo Providers
Third-party algo providers (fintech platforms, trading tool vendors) must be empaneled 
with the stock exchange before offering algo services through any broker. Empanelment 
criteria include technology audit, capital adequacy, and compliance infrastructure.

2.4 Black Box Algorithms
If an algo provider offers "Black Box" algorithms where the trading logic is not 
transparent to the investor, the provider must register as a Research Analyst (RA) 
with SEBI. Detailed research reports must be maintained for each black box strategy.

2.5 Technical Safeguards
(a) Static IP: All API access must use unique, broker-whitelisted static IP addresses.
(b) OAuth: Only OAuth authentication is permitted. All legacy API keys and password-based 
authentication must be migrated.
(c) Rate Limiting: Brokers must implement rate limiting. Any client exceeding 10 orders 
per second through API is automatically classified as algo trading.

3. Compliance Timeline
Original effective date: August 1, 2025
This circular is effective for all new algo deployments from the date of issuance.
Full compliance (Algo-ID on every order) mandatory from: April 1, 2026.
"""

EXTENSION_CIRCULAR_TEXT = """
SECURITIES AND EXCHANGE BOARD OF INDIA
Circular No.: SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/167
Date: August 27, 2025
Subject: Algo Trading Framework — Phased Implementation Milestones

In partial modification of Circular No. SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/0000013 
dated February 4, 2025, the following phased milestones are prescribed:

1. Phased Timeline

1.1 Registration Application Deadline: October 31, 2025
All stock brokers offering API-based trading must submit their algo registration 
application to the stock exchange by October 31, 2025. This includes the list of 
all active algorithms, third-party algo providers, and technical infrastructure details.

1.2 Registration Completion: November 30, 2025
Stock exchanges shall complete the registration process and assign Algo-IDs to all 
qualifying algorithms by November 30, 2025.

1.3 Mock Trading Session: January 3, 2026
A mandatory mock trading session shall be conducted on January 3, 2026, to test 
Algo-ID tagging, order routing, and surveillance integration. All brokers with 
registered algos must participate.

1.4 Onboarding Restriction: January 5, 2026
Any stock broker who has not completed algo registration by January 5, 2026, shall be 
barred from onboarding new API-based algo trading clients until registration is complete.

1.5 Full Enforcement: April 1, 2026
From April 1, 2026, every order placed through an API must carry a valid Algo-ID. 
Orders without Algo-ID will be rejected by the exchange trading system. Non-compliant 
brokers face disciplinary action including suspension of API trading facilities.

2. Audit Log Retention
All stock brokers must maintain a minimum 5-year retention policy for algo trading 
audit logs, including: order logs, modification logs, API access logs, and 
algo performance data. This retention requirement is effective immediately and 
applies to all historical data from the date of commencement of API trading.

3. Reporting Requirements
Monthly algo trading activity reports must be submitted to the exchange, including:
total algo orders, Algo-ID utilization, API uptime, and any incidents of 
non-compliance or system failures.
"""


def seed():
    """Run the full seed pipeline."""
    print("=" * 60)
    print("Saathi — Seeding Demo Data")
    print("Intermediary: Stock Brokers")
    print("Corpus: SEBI Master Circulars for Stock Brokers")
    print("Scenario: Algo Trading Compliance Lifecycle")
    print("=" * 60)

    create_db_and_tables()

    with Session(engine) as session:
        # Check if already seeded
        existing_broker = session.exec(
            __import__("sqlmodel").select(Broker)
        ).first()
        if existing_broker:
            print("\n⚠️  Database already seeded. Delete saathi.db to re-seed.")
            return

    # ─── 1. Ingest Master Circular ──────────────────────────────────────
    print("\n📄 Ingesting Master Circular (SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/90)...")
    print("   This calls the LLM to extract obligations — may take 15-30 seconds.")

    from pydantic import BaseModel

    class FakeIngestReq:
        text = MASTER_CIRCULAR_TEXT
        ref_number = "SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/90"
        issue_date = "2025-06-17"
        source_type = "master"

    with Session(engine) as session:
        result1 = ingest_circular(FakeIngestReq(), session)
        print(f"   ✅ Extracted {result1['obligations_extracted']} obligations")

    # ─── 2. Ingest Algo Trading Circular ────────────────────────────────
    print("\n📄 Ingesting Algo Trading Framework (SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/0000013)...")

    class FakeAlgoReq:
        text = ALGO_TRADING_CIRCULAR_TEXT
        ref_number = "SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/0000013"
        issue_date = "2025-02-04"
        source_type = "master"

    with Session(engine) as session:
        result2 = ingest_circular(FakeAlgoReq(), session)
        print(f"   ✅ Extracted {result2['obligations_extracted']} obligations")

    # ─── 3. Ingest Extension/Amendment Circular ─────────────────────────
    print("\n📄 Ingesting Amendment — Phased Milestones (SEBI/HO/MIRSD/.../2025/167)...")

    class FakeAmendReq:
        text = EXTENSION_CIRCULAR_TEXT
        ref_number = "SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/167"
        issue_date = "2025-08-27"
        original_ref = "SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/0000013"

    with Session(engine) as session:
        result3 = ingest_amendment(FakeAmendReq(), session)
        print(f"   ✅ Amendment processed")

    # ─── 4. Create Demo Broker ──────────────────────────────────────────
    print("\n🏢 Creating demo broker (mid-size, 45k clients, algo trading)...")

    with Session(engine) as session:
        broker = Broker(
            name="Apex Securities Ltd",
            is_qsb=False,
            client_count=45000,
            business_lines=["equities", "algo_trading"],
        )
        session.add(broker)
        session.commit()
        session.refresh(broker)
        broker_id = broker.id
        print(f"   ✅ Broker created: {broker.name} (ID: {broker_id})")

    # ─── 5. Seed Partial Evidence ───────────────────────────────────────
    print("\n📋 Seeding partial evidence...")

    with Session(engine) as session:
        # Find algo-related obligations
        from sqlmodel import select
        algo_obs = session.exec(
            select(Obligation).where(
                Obligation.category == "algo_trading",
                Obligation.status == "active",
            )
        ).all()

        # Find static IP obligation and submit passing evidence
        static_ip_ob = None
        algo_id_ob = None
        audit_log_ob = None

        for ob in algo_obs:
            lower_title = ob.title.lower()
            lower_summary = ob.plain_summary.lower()
            if "static ip" in lower_title or "static ip" in lower_summary or "ip whitelist" in lower_summary:
                static_ip_ob = ob
            elif "algo-id" in lower_title or "algo id" in lower_summary or "algo registration" in lower_title or "registration" in lower_title:
                if not algo_id_ob:
                    algo_id_ob = ob
            elif "audit log" in lower_title or "retention" in lower_summary or "5-year" in lower_summary or "5 year" in lower_summary:
                audit_log_ob = ob

        # ✅ Static IP whitelisting — PASS
        if static_ip_ob:
            ev = Evidence(
                obligation_id=static_ip_ob.id,
                broker_id=broker_id,
                artifact_type="text",
                artifact_text=(
                    "API Access Control Log — Apex Securities Ltd\n"
                    "Date: March 15, 2026\n\n"
                    "All API clients have been migrated to static IP whitelisting.\n"
                    "Current whitelisted IPs:\n"
                    "- 203.0.113.10 (Algo Server 1)\n"
                    "- 203.0.113.11 (Algo Server 2)\n"
                    "- 198.51.100.5 (Backup)\n\n"
                    "OAuth 2.0 authentication enforced since Feb 2026.\n"
                    "Legacy API keys deprecated and revoked on March 1, 2026.\n"
                    "Two-factor authentication enabled for all API users.\n\n"
                    "Verified by: IT Security Team\n"
                    "Audit trail reference: SEC-AUDIT-2026-0342"
                ),
                verdict="pass",
                reasoning=(
                    "Evidence confirms static IP whitelisting is in place with "
                    "OAuth authentication and 2FA, meeting the requirements under "
                    "Para 6.1.4 of the Master Circular."
                ),
                submitted_at=datetime(2026, 3, 15, 14, 30, 0),
            )
            session.add(ev)
            print(f"   ✅ Static IP whitelisting evidence: PASS")
        else:
            print(f"   ⚠️  Could not find Static IP obligation to seed evidence")

        # ❌ Algo-ID registration — MISSING (will show as overdue)
        if algo_id_ob:
            print(f"   ❌ Algo-ID registration: NO EVIDENCE (overdue since Apr 1, 2026)")
        else:
            print(f"   ⚠️  Could not find Algo-ID obligation")

        # ❌ 5-year audit log retention — MISSING (will show as overdue)
        if audit_log_ob:
            print(f"   ❌ 5-year audit log retention: NO EVIDENCE")
        else:
            print(f"   ⚠️  Could not find audit log retention obligation")

        session.commit()

    # ─── 6. Create a receipt for the passing evidence ───────────────────
    if static_ip_ob:
        from app.hash_chain import create_receipt
        from app.qr_generator import generate_qr

        with Session(engine) as session:
            receipt = create_receipt(
                session=session,
                event_type="evidence_pass",
                summary="Verified: Static IP whitelisting and OAuth authentication",
                actor="compliance_team",
                obligation_id=static_ip_ob.id,
                broker_id=broker_id,
            )
            qr_path = generate_qr(receipt.id, receipt.hash, receipt.timestamp)
            receipt.qr_path = qr_path
            session.add(receipt)
            session.commit()
            print(f"\n🧾 Receipt created with hash chain (receipt #{receipt.id})")

    print("\n" + "=" * 60)
    print("✅ Seeding complete!")
    print(f"   Broker ID: {broker_id}")
    print(f"   Use this ID in the frontend (stored in localStorage)")
    print("=" * 60)


if __name__ == "__main__":
    seed()
