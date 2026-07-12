"""
Evidence router — submit compliance evidence and get AI verdict.

POST /evidence: Submit text evidence, LLM evaluates it.
On pass: creates a receipt in the hash chain.
"""

from fastapi import APIRouter, Depends
from sqlmodel import Session
from pydantic import BaseModel
from app.database import get_session
from app.models import Obligation, Evidence
from app.llm_client import evaluate_evidence
from app.hash_chain import create_receipt
from app.qr_generator import generate_qr

router = APIRouter(tags=["evidence"])


class EvidenceRequest(BaseModel):
    obligation_id: int
    broker_id: int
    artifact_text: str


@router.post("/evidence")
def submit_evidence(req: EvidenceRequest, session: Session = Depends(get_session)):
    """
    Submit text evidence for an obligation. LLM evaluates it.
    
    On pass: 
      1. Creates receipt in hash chain
      2. Generates QR code
      3. Returns confetti trigger
    
    Demo scope: text-only evidence. Production would support PDFs, logs, screenshots.
    """
    obligation = session.get(Obligation, req.obligation_id)
    if not obligation:
        return {"error": "Obligation not found"}

    # LLM evaluation
    result = evaluate_evidence(
        obligation_title=obligation.title,
        obligation_summary=obligation.plain_summary,
        clause_ref=obligation.clause_ref,
        what_to_do=obligation.what_to_do,
        evidence_needed=obligation.evidence_needed or [],
        evidence_text=req.artifact_text,
    )

    # Store evidence
    evidence = Evidence(
        obligation_id=req.obligation_id,
        broker_id=req.broker_id,
        artifact_type="text",
        artifact_text=req.artifact_text,
        verdict=result["verdict"],
        reasoning=result["reasoning"],
    )
    session.add(evidence)
    session.commit()
    session.refresh(evidence)

    response = {
        "evidence_id": evidence.id,
        "verdict": result["verdict"],
        "reasoning": result["reasoning"],
        "confetti": result["verdict"] == "pass",
    }

    # On pass: create receipt + QR
    if result["verdict"] == "pass":
        receipt = create_receipt(
            session=session,
            event_type="evidence_pass",
            summary=f"Verified: {obligation.title}",
            actor="compliance_team",
            obligation_id=obligation.id,
            broker_id=req.broker_id,
        )

        qr_path = generate_qr(receipt.id, receipt.hash, receipt.timestamp)
        receipt.qr_path = qr_path
        session.add(receipt)
        session.commit()

        response["receipt_id"] = receipt.id
        response["receipt_hash"] = receipt.hash

    return response
