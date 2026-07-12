"""
Circular ingestion router.

POST /circulars/ingest: Ingest a new SEBI circular, extract obligations via LLM.
POST /circulars/ingest-amendment: Ingest an amendment, diff against existing obligations.
GET  /circulars/changes: Get all "What Changed" cards for the inbox.
"""

import hashlib
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from pydantic import BaseModel
from typing import Optional
from app.database import get_session
from app.models import Circular, Obligation
from app.llm_client import extract_obligations, diff_amendments

router = APIRouter(prefix="/circulars", tags=["circulars"])


class IngestRequest(BaseModel):
    text: str
    ref_number: str
    issue_date: str  # ISO date
    source_type: str = "master"  # master | amendment | advisory


class AmendmentRequest(BaseModel):
    text: str
    ref_number: str
    issue_date: str
    original_ref: Optional[str] = None  # ref of the circular being amended


class ChangeCard(BaseModel):
    circular_ref: str
    issue_date: str
    summary: str
    changes: list[dict]


@router.post("/ingest")
def ingest_circular(req: IngestRequest, session: Session = Depends(get_session)):
    """
    Ingest a SEBI circular. LLM extracts obligations.
    Caching: if doc_hash already exists, skip re-processing.
    """
    doc_hash = hashlib.sha256(req.text.encode("utf-8")).hexdigest()

    # Check cache
    existing = session.exec(
        select(Circular).where(Circular.doc_hash == doc_hash)
    ).first()
    if existing:
        obligations = session.exec(
            select(Obligation).where(Obligation.source_circular_id == existing.id)
        ).all()
        return {
            "circular_id": existing.id,
            "cached": True,
            "obligations_extracted": len(obligations),
            "obligations": [_ob_to_dict(ob) for ob in obligations],
        }

    # Store circular
    circular = Circular(
        title=f"SEBI Circular {req.ref_number}",
        ref_number=req.ref_number,
        issue_date=date.fromisoformat(req.issue_date),
        source_type=req.source_type,
        raw_text=req.text,
        doc_hash=doc_hash,
    )
    session.add(circular)
    session.commit()
    session.refresh(circular)

    # LLM extraction
    raw_obligations = extract_obligations(req.text, req.ref_number, req.issue_date)

    created = []
    for ob_data in raw_obligations:
        ob = Obligation(
            source_circular_id=circular.id,
            clause_ref=ob_data.get("clause_ref", ""),
            title=ob_data.get("title", "Untitled"),
            plain_summary=ob_data.get("plain_summary", ""),
            category=ob_data.get("category", "registration_governance"),
            applies_to=ob_data.get("applies_to", ["stockbroker"]),
            what_to_do=ob_data.get("what_to_do", ""),
            how_often=ob_data.get("how_often", "once"),
            effective_date=_parse_date(ob_data.get("effective_date")),
            deadline=_parse_date(ob_data.get("deadline")),
            evidence_needed=ob_data.get("evidence_needed", []),
            penalty_note=ob_data.get("penalty_note", ""),
            status="active",
            version=1,
            confidence_score=ob_data.get("confidence_score", 0.8),
            needs_review=ob_data.get("confidence_score", 0.8) < 0.7,
        )
        session.add(ob)
        session.commit()
        session.refresh(ob)
        created.append(ob)

    return {
        "circular_id": circular.id,
        "cached": False,
        "obligations_extracted": len(created),
        "obligations": [_ob_to_dict(ob) for ob in created],
    }


@router.post("/ingest-amendment")
def ingest_amendment(req: AmendmentRequest, session: Session = Depends(get_session)):
    """
    Ingest an amendment circular. LLM diffs against existing obligations.
    Creates new obligation versions, marks old ones as superseded.
    """
    doc_hash = hashlib.sha256(req.text.encode("utf-8")).hexdigest()

    existing = session.exec(
        select(Circular).where(Circular.doc_hash == doc_hash)
    ).first()
    if existing:
        return {"circular_id": existing.id, "cached": True, "message": "Already ingested."}

    # Store amendment circular
    circular = Circular(
        title=f"SEBI Amendment {req.ref_number}",
        ref_number=req.ref_number,
        issue_date=date.fromisoformat(req.issue_date),
        source_type="amendment",
        raw_text=req.text,
        doc_hash=doc_hash,
    )
    session.add(circular)
    session.commit()
    session.refresh(circular)

    # Get existing active obligations
    active_obligations = session.exec(
        select(Obligation).where(Obligation.status == "active")
    ).all()

    existing_obs_data = [_ob_to_dict(ob) for ob in active_obligations]

    # LLM diff
    diff_result = diff_amendments(
        original_obligations=existing_obs_data,
        amendment_text=req.text,
        amendment_ref=req.ref_number,
        amendment_date=req.issue_date,
    )

    changes_applied = []
    for change in diff_result.get("changes", []):
        change_type = change.get("change_type", "new")

        if change_type == "changed":
            # Find the existing obligation to supersede
            old_ob = _find_matching_obligation(
                active_obligations, change.get("clause_ref", ""), change.get("title", "")
            )
            if old_ob:
                old_ob.status = "superseded"
                session.add(old_ob)

                new_ob = Obligation(
                    source_circular_id=circular.id,
                    clause_ref=change.get("clause_ref", old_ob.clause_ref),
                    title=change.get("title", old_ob.title),
                    plain_summary=change.get("new_plain_summary", ""),
                    category=change.get("category", old_ob.category),
                    applies_to=change.get("applies_to", old_ob.applies_to),
                    what_to_do=change.get("what_to_do", old_ob.what_to_do),
                    how_often=change.get("how_often", old_ob.how_often),
                    effective_date=_parse_date(change.get("effective_date")),
                    deadline=_parse_date(change.get("deadline")),
                    evidence_needed=change.get("evidence_needed", old_ob.evidence_needed),
                    penalty_note=change.get("penalty_note", old_ob.penalty_note),
                    status="active",
                    supersedes_id=old_ob.id,
                    version=old_ob.version + 1,
                    confidence_score=change.get("confidence_score", 0.8),
                    needs_review=change.get("confidence_score", 0.8) < 0.7,
                )
                session.add(new_ob)
            else:
                # Couldn't find match, treat as new
                new_ob = _create_obligation_from_change(change, circular.id, session)

        elif change_type == "new":
            new_ob = _create_obligation_from_change(change, circular.id, session)

        elif change_type == "repealed":
            old_ob = _find_matching_obligation(
                active_obligations, change.get("clause_ref", ""), change.get("title", "")
            )
            if old_ob:
                old_ob.status = "repealed"
                session.add(old_ob)

        changes_applied.append(change)

    session.commit()

    # Store the change card for the inbox
    change_card = {
        "circular_ref": req.ref_number,
        "issue_date": req.issue_date,
        "summary": diff_result.get("summary", "Amendment processed."),
        "changes": changes_applied,
    }

    return {
        "circular_id": circular.id,
        "cached": False,
        "change_card": change_card,
    }


@router.get("/changes")
def get_changes(session: Session = Depends(get_session)):
    """Get all amendment circulars with their change summaries for the inbox."""
    amendments = session.exec(
        select(Circular).where(Circular.source_type == "amendment")
    ).all()

    cards = []
    for amend in amendments:
        # Get obligations created from this amendment
        new_obs = session.exec(
            select(Obligation).where(Obligation.source_circular_id == amend.id)
        ).all()

        # Get superseded obligations
        changes = []
        for ob in new_obs:
            if ob.supersedes_id:
                old_ob = session.get(Obligation, ob.supersedes_id)
                changes.append({
                    "change_type": "changed",
                    "old_plain_summary": old_ob.plain_summary if old_ob else "",
                    "new_plain_summary": ob.plain_summary,
                    "title": ob.title,
                    "category": ob.category,
                })
            else:
                changes.append({
                    "change_type": "new",
                    "new_plain_summary": ob.plain_summary,
                    "title": ob.title,
                    "category": ob.category,
                })

        # Check for repealed obligations linked to this circular's date
        repealed = session.exec(
            select(Obligation).where(
                Obligation.status == "repealed",
            )
        ).all()
        for ob in repealed:
            if ob.source_circular_id != amend.id:
                changes.append({
                    "change_type": "repealed",
                    "old_plain_summary": ob.plain_summary,
                    "title": ob.title,
                    "category": ob.category,
                })

        cards.append({
            "circular_ref": amend.ref_number,
            "circular_title": amend.title,
            "issue_date": amend.issue_date.isoformat(),
            "summary": f"SEBI updated rules on {amend.issue_date.isoformat()}. {len(changes)} thing(s) changed.",
            "changes": changes,
        })

    return cards


# ─── Helpers ─────────────────────────────────────────────────────────────

def _parse_date(val) -> Optional[date]:
    if not val:
        return None
    if isinstance(val, date):
        return val
    try:
        return date.fromisoformat(str(val))
    except (ValueError, TypeError):
        return None


def _ob_to_dict(ob: Obligation) -> dict:
    return {
        "id": ob.id,
        "clause_ref": ob.clause_ref,
        "title": ob.title,
        "plain_summary": ob.plain_summary,
        "category": ob.category,
        "applies_to": ob.applies_to,
        "what_to_do": ob.what_to_do,
        "how_often": ob.how_often,
        "effective_date": ob.effective_date.isoformat() if ob.effective_date else None,
        "deadline": ob.deadline.isoformat() if ob.deadline else None,
        "evidence_needed": ob.evidence_needed,
        "penalty_note": ob.penalty_note,
        "status": ob.status,
        "version": ob.version,
        "confidence_score": ob.confidence_score,
        "needs_review": ob.needs_review,
    }


def _find_matching_obligation(
    obligations: list[Obligation], clause_ref: str, title: str
) -> Optional[Obligation]:
    """Find the best matching existing obligation by clause ref or title."""
    # Try exact clause match first
    for ob in obligations:
        if ob.clause_ref and clause_ref and ob.clause_ref.lower() == clause_ref.lower():
            return ob
    # Fuzzy title match
    for ob in obligations:
        if title and ob.title and title.lower() in ob.title.lower():
            return ob
    return None


def _create_obligation_from_change(change: dict, circular_id: int, session: Session) -> Obligation:
    """Create a new obligation from a change dict."""
    ob = Obligation(
        source_circular_id=circular_id,
        clause_ref=change.get("clause_ref", ""),
        title=change.get("title", "New Obligation"),
        plain_summary=change.get("new_plain_summary", ""),
        category=change.get("category", "registration_governance"),
        applies_to=change.get("applies_to", ["stockbroker"]),
        what_to_do=change.get("what_to_do", ""),
        how_often=change.get("how_often", "once"),
        effective_date=_parse_date(change.get("effective_date")),
        deadline=_parse_date(change.get("deadline")),
        evidence_needed=change.get("evidence_needed", []),
        penalty_note=change.get("penalty_note", ""),
        status="active",
        version=1,
        confidence_score=change.get("confidence_score", 0.8),
        needs_review=change.get("confidence_score", 0.8) < 0.7,
    )
    session.add(ob)
    return ob
