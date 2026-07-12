"""
SHA-256 hash chain for tamper-evident audit trail.

Each receipt's hash = sha256(prev_hash + event_type + payload + timestamp).
To verify: walk the chain and recompute each hash. Any mismatch = tamper detected.
"""

import hashlib
import json
from datetime import datetime
from typing import Optional
from sqlmodel import Session, select
from app.models import Receipt


def compute_hash(
    prev_hash: str,
    event_type: str,
    obligation_id: Optional[int],
    actor: str,
    timestamp: str,
    summary: str,
) -> str:
    """Compute SHA-256 hash for a receipt entry."""
    payload = f"{prev_hash}|{event_type}|{obligation_id}|{actor}|{timestamp}|{summary}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


GENESIS_HASH = "0" * 64


def create_receipt(
    session: Session,
    event_type: str,
    summary: str,
    actor: str = "system",
    obligation_id: Optional[int] = None,
    broker_id: Optional[int] = None,
) -> Receipt:
    """
    Create a new receipt linked to the previous one in the hash chain.
    Returns the created receipt (already committed).
    """
    # Get the last receipt's hash
    last_receipt = session.exec(
        select(Receipt).order_by(Receipt.id.desc()).limit(1)  # type: ignore[union-attr]
    ).first()

    prev_hash = last_receipt.hash if last_receipt else GENESIS_HASH
    now = datetime.utcnow()
    timestamp_str = now.isoformat()

    new_hash = compute_hash(
        prev_hash=prev_hash,
        event_type=event_type,
        obligation_id=obligation_id,
        actor=actor,
        timestamp=timestamp_str,
        summary=summary,
    )

    receipt = Receipt(
        prev_hash=prev_hash,
        hash=new_hash,
        event_type=event_type,
        obligation_id=obligation_id,
        broker_id=broker_id,
        actor=actor,
        timestamp=now,
        summary=summary,
        qr_path="",  # filled after QR generation
    )
    session.add(receipt)
    session.commit()
    session.refresh(receipt)
    return receipt


def verify_chain(session: Session) -> dict:
    """
    Walk the entire receipt chain and verify each hash.
    Returns {valid: bool, total: int, break_at: int|None}.
    """
    receipts = session.exec(
        select(Receipt).order_by(Receipt.id.asc())  # type: ignore[union-attr]
    ).all()

    if not receipts:
        return {"valid": True, "total": 0, "break_at": None}

    for i, receipt in enumerate(receipts):
        expected_prev = receipts[i - 1].hash if i > 0 else GENESIS_HASH

        if receipt.prev_hash != expected_prev:
            return {"valid": False, "total": len(receipts), "break_at": i + 1}

        recomputed = compute_hash(
            prev_hash=receipt.prev_hash,
            event_type=receipt.event_type,
            obligation_id=receipt.obligation_id,
            actor=receipt.actor,
            timestamp=receipt.timestamp.isoformat(),
            summary=receipt.summary,
        )

        if receipt.hash != recomputed:
            return {"valid": False, "total": len(receipts), "break_at": i + 1}

    return {"valid": True, "total": len(receipts), "break_at": None}
