"""
Mock Seed data script for Saathi demo.

Bypasses the Gemini API to avoid Free Tier Rate Limit exhaustion.
Directly inserts the expected output of the LLM extraction.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

from sqlmodel import Session, select
from app.database import create_db_and_tables, engine
from app.models import Broker, Evidence, Obligation, Circular
from datetime import datetime, date
import hashlib

def seed():
    print("=" * 60)
    print("Saathi — Seeding Demo Data (MOCKED / NO LLM)")
    print("=" * 60)

    create_db_and_tables()

    with Session(engine) as session:
        existing_broker = session.exec(select(Broker)).first()
        if existing_broker:
            print("\n⚠️  Database already seeded. Delete sebi.db to re-seed.")
            return

        # 1. Master Circular
        circ1 = Circular(
            title="Master Circular for Stock Brokers",
            ref_number="SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/90",
            issue_date=date(2025, 6, 17),
            source_type="master",
            raw_text="Master Circular...",
            doc_hash=hashlib.sha256(b"master").hexdigest()
        )
        session.add(circ1)
        session.commit()
        session.refresh(circ1)

        # 2. Algo Trading Circular
        circ2 = Circular(
            title="Safer participation of retail investors in Algorithmic Trading",
            ref_number="SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/0000013",
            issue_date=date(2025, 2, 4),
            source_type="master",
            raw_text="Algo Trading...",
            doc_hash=hashlib.sha256(b"algo").hexdigest()
        )
        session.add(circ2)
        session.commit()
        session.refresh(circ2)

        # 3. Amendment Circular
        circ3 = Circular(
            title="Algo Trading Framework — Phased Implementation Milestones",
            ref_number="SEBI/HO/MIRSD/MIRSD-PoD/P/CIR/2025/167",
            issue_date=date(2025, 8, 27),
            source_type="amendment",
            raw_text="Amendment...",
            doc_hash=hashlib.sha256(b"amend").hexdigest()
        )
        session.add(circ3)
        session.commit()
        session.refresh(circ3)

        # Create Obligations
        ob1 = Obligation(
            source_circular_id=circ2.id,
            clause_ref="6.1.4 API Access Controls",
            title="Static IP Whitelisting",
            plain_summary="Restrict all API access to pre-registered static IP addresses using OAuth and 2FA.",
            category="algo_trading",
            applies_to=["Stock Broker"],
            what_to_do="Configure API gateway to only accept connections from whitelisted static IPs.",
            how_often="ongoing",
            effective_date=date(2025, 8, 1),
            status="active"
        )
        
        ob2 = Obligation(
            source_circular_id=circ3.id,
            clause_ref="1.5 Full Enforcement",
            title="Algo-ID Registration",
            plain_summary="Every algorithmic trading strategy must be registered with the exchange and assigned a unique Algo-ID before use.",
            category="algo_trading",
            applies_to=["Stock Broker"],
            what_to_do="Submit algo details to the exchange and obtain an Algo-ID.",
            how_often="once",
            deadline=date(2026, 4, 1),
            status="active"
        )
        
        ob3 = Obligation(
            source_circular_id=circ3.id,
            clause_ref="2. Audit Log Retention",
            title="5-Year Audit Log Retention",
            plain_summary="Maintain algorithmic trading audit logs for a minimum of 5 years.",
            category="algo_trading",
            applies_to=["Stock Broker"],
            what_to_do="Configure log retention policies for all API trading activities to 5 years.",
            how_often="ongoing",
            effective_date=date(2025, 8, 27),
            status="active"
        )

        session.add_all([ob1, ob2, ob3])
        session.commit()

        # Create Broker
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

        # Seed Evidence for Static IP
        ev = Evidence(
            obligation_id=ob1.id,
            broker_id=broker_id,
            artifact_type="text",
            artifact_text="API Access Control Log — Apex Securities Ltd\nDate: March 15, 2026\n\nAll API clients have been migrated to static IP whitelisting...",
            verdict="pass",
            reasoning="Evidence confirms static IP whitelisting is in place.",
            submitted_at=datetime(2026, 3, 15, 14, 30, 0),
        )
        session.add(ev)
        session.commit()

        # Create Receipt
        from app.hash_chain import create_receipt
        from app.qr_generator import generate_qr
        receipt = create_receipt(
            session=session,
            event_type="evidence_pass",
            summary="Verified: Static IP whitelisting and OAuth authentication",
            actor="compliance_team",
            obligation_id=ob1.id,
            broker_id=broker_id,
        )
        qr_path = generate_qr(receipt.id, receipt.hash, receipt.timestamp)
        receipt.qr_path = qr_path
        session.add(receipt)
        session.commit()

        print("✅ Mock data seeded successfully!")

if __name__ == "__main__":
    seed()
