"""
Receipts router — bank-statement style audit trail.

GET  /broker/{id}/receipts: Reverse-chronological receipt feed.
GET  /receipts/{id}/qr: Serve QR image path.
POST /receipts/verify: Verify hash chain integrity.
"""

from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.database import get_session
from app.models import Receipt
from app.hash_chain import verify_chain

router = APIRouter(tags=["receipts"])


@router.get("/broker/{broker_id}/receipts")
def get_receipts(broker_id: int, session: Session = Depends(get_session)):
    """Get all receipts for a broker, newest first (bank-statement style)."""
    receipts = session.exec(
        select(Receipt)
        .where(Receipt.broker_id == broker_id)
        .order_by(Receipt.timestamp.desc())  # type: ignore[union-attr]
    ).all()

    return [
        {
            "id": r.id,
            "event_type": r.event_type,
            "summary": r.summary,
            "timestamp": r.timestamp.isoformat(),
            "hash": r.hash,
            "prev_hash": r.prev_hash,
            "qr_path": r.qr_path,
            "obligation_id": r.obligation_id,
            "actor": r.actor,
        }
        for r in receipts
    ]


@router.get("/receipts/{receipt_id}/detail")
def get_receipt_detail(receipt_id: int, session: Session = Depends(get_session)):
    """Get full detail of a single receipt including hash and QR path."""
    receipt = session.get(Receipt, receipt_id)
    if not receipt:
        return {"error": "Receipt not found"}

    return {
        "id": receipt.id,
        "event_type": receipt.event_type,
        "summary": receipt.summary,
        "timestamp": receipt.timestamp.isoformat(),
        "hash": receipt.hash,
        "prev_hash": receipt.prev_hash,
        "qr_path": receipt.qr_path,
        "obligation_id": receipt.obligation_id,
        "actor": receipt.actor,
    }


class VerifyRequest(BaseModel):
    broker_id: int = 0  # 0 = verify entire chain


@router.post("/receipts/verify")
def verify_receipts(req: VerifyRequest = None, session: Session = Depends(get_session)):
    """
    Verify the entire hash chain — recompute every hash and check for breaks.
    This IS the audit-trail tamper-evidence feature, presented as
    "prove nothing was edited" to the user.
    """
    result = verify_chain(session)

    if result["valid"]:
        return {
            "valid": True,
            "message": f"All {result['total']} receipts are intact. Nothing has been edited.",
            "total": result["total"],
        }
    else:
        return {
            "valid": False,
            "message": f"Problem found at receipt #{result['break_at']}. The chain may have been tampered with.",
            "total": result["total"],
            "break_at": result["break_at"],
        }
