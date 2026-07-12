"""
Checklist router — Trello-style board data.

GET /broker/{id}/checklist: Returns obligations in 4 columns
(To Do, Evidence Uploaded, Verified, Overdue).
Column assignment is deterministic — no AI involved.
"""

from datetime import date, datetime
from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from app.database import get_session
from app.models import Obligation, Broker, Evidence
from app.routers.onboarding import _filter_obligations_for_broker

router = APIRouter(prefix="/broker", tags=["checklist"])


@router.get("/{broker_id}/checklist")
def get_checklist(broker_id: int, category: str = None, session: Session = Depends(get_session)):
    """
    Get the checklist for a broker, grouped into 4 columns.
    
    Column logic (deterministic, no AI):
      - Overdue: deadline < today AND not verified (highest priority)
      - Verified: has evidence with verdict = pass
      - Evidence Uploaded: has evidence with verdict = partial/fail/pending
      - To Do: everything else
    
    Optional category filter for dashboard tile click-through.
    """
    broker = session.get(Broker, broker_id)
    if not broker:
        return {"error": "Broker not found"}

    # Get all active obligations matching this broker
    all_obligations = session.exec(
        select(Obligation).where(Obligation.status == "active")
    ).all()

    obligations = _filter_obligations_for_broker(all_obligations, broker)

    if category:
        obligations = [ob for ob in obligations if ob.category == category]

    today = date.today()
    columns = {
        "todo": [],
        "evidence_uploaded": [],
        "verified": [],
        "overdue": [],
    }

    for ob in obligations:
        # Get latest evidence for this obligation + broker
        evidence = session.exec(
            select(Evidence)
            .where(Evidence.obligation_id == ob.id, Evidence.broker_id == broker_id)
            .order_by(Evidence.submitted_at.desc())  # type: ignore[union-attr]
        ).first()

        card = _make_card(ob, evidence)

        if evidence and evidence.verdict == "pass":
            columns["verified"].append(card)
        elif ob.deadline and ob.deadline < today and (not evidence or evidence.verdict != "pass"):
            columns["overdue"].append(card)
        elif evidence and evidence.verdict in ("partial", "fail", "pending"):
            columns["evidence_uploaded"].append(card)
        else:
            if ob.deadline and ob.deadline < today:
                columns["overdue"].append(card)
            else:
                columns["todo"].append(card)

    return {
        "broker_id": broker_id,
        "broker_name": broker.name,
        "columns": columns,
        "total": sum(len(v) for v in columns.values()),
    }


def _make_card(ob: Obligation, evidence: Evidence = None) -> dict:
    """Build a checklist card from an obligation."""
    today = date.today()
    is_overdue = ob.deadline and ob.deadline < today

    card = {
        "id": ob.id,
        "title": ob.title,
        "plain_summary": ob.plain_summary,
        "category": ob.category,
        "clause_ref": ob.clause_ref,
        "what_to_do": ob.what_to_do,
        "how_often": ob.how_often,
        "deadline": ob.deadline.isoformat() if ob.deadline else None,
        "is_overdue": is_overdue,
        "evidence_needed": ob.evidence_needed,
        "penalty_note": ob.penalty_note,
        "effective_date": ob.effective_date.isoformat() if ob.effective_date else None,
        "version": ob.version,
        "confidence_score": ob.confidence_score,
        "needs_review": ob.needs_review,
    }

    if evidence:
        card["latest_evidence"] = {
            "id": evidence.id,
            "verdict": evidence.verdict,
            "reasoning": evidence.reasoning,
            "submitted_at": evidence.submitted_at.isoformat(),
        }

    return card
