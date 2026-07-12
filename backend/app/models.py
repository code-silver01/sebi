from __future__ import annotations
"""
Saathi Data Models — SQLModel definitions for all tables.

Regulatory Corpus: SEBI Master Circulars for Stock Brokers
Intermediary Category: Stock Brokers (including Qualified Stock Brokers)
"""

from sqlmodel import SQLModel, Field, Column, JSON
from typing import Optional, List, Union
from datetime import date, datetime


class Circular(SQLModel, table=True):
    """A SEBI circular ingested into the system."""
    id: Union[int, None] = Field(default=None, primary_key=True)
    title: str
    ref_number: str = Field(index=True, unique=True)
    issue_date: date
    source_type: str = Field(description="master | amendment | advisory")
    raw_text: str
    doc_hash: str = Field(index=True, unique=True)


class Obligation(SQLModel, table=True):
    """
    A single compliance obligation extracted from a SEBI circular.
    
    Each obligation is a concrete, actionable requirement that a broker
    must fulfill. The plain_summary is the ONE sentence shown on cards —
    no legalese, no jargon.
    """
    id: Union[int, None] = Field(default=None, primary_key=True)
    source_circular_id: int = Field(foreign_key="circular.id", index=True)
    clause_ref: str = Field(description="e.g. 'Chapter 6, Para 6.1.2'")
    title: str
    plain_summary: str = Field(
        description="One plain-English sentence a non-lawyer understands in 5 seconds"
    )
    category: str = Field(
        default="registration_governance",
        description="Fixed taxonomy key: registration_governance, risk_management, "
                    "cybersecurity, grievance_redressal, algo_trading, margin_funds"
    )
    applies_to: List[str] = Field(default=[], sa_column=Column(JSON))
    what_to_do: str
    how_often: str = Field(default="once")
    effective_date: Optional[date] = None
    deadline: Optional[date] = None
    evidence_needed: List[str] = Field(default=[], sa_column=Column(JSON))
    penalty_note: str = Field(default="")
    status: str = Field(default="active", description="active | superseded | repealed")
    supersedes_id: Optional[int] = Field(default=None, foreign_key="obligation.id")
    version: int = Field(default=1)
    confidence_score: float = Field(
        default=1.0,
        description="LLM confidence in extraction accuracy (0.0-1.0). "
                    "Below 0.7 flags for manual review."
    )
    needs_review: bool = Field(default=False)


class Broker(SQLModel, table=True):
    """A brokerage firm using Saathi."""
    id: Union[int, None] = Field(default=None, primary_key=True)
    name: str
    is_qsb: bool = Field(default=False, description="Qualified Stock Broker")
    client_count: int = Field(default=0)
    business_lines: List[str] = Field(default=[], sa_column=Column(JSON))


class Evidence(SQLModel, table=True):
    """
    A piece of evidence submitted by a broker to prove compliance
    with an obligation. Demo scope: text-only evidence.
    Production would support PDFs, logs, screenshots.
    """
    id: Union[int, None] = Field(default=None, primary_key=True)
    obligation_id: int = Field(foreign_key="obligation.id", index=True)
    broker_id: int = Field(foreign_key="broker.id", index=True)
    submitted_at: datetime = Field(default_factory=datetime.utcnow)
    artifact_type: str = Field(default="text")
    artifact_text: str
    verdict: str = Field(
        default="pending",
        description="pass | partial | fail | stale"
    )
    reasoning: str = Field(
        default="",
        description="1-2 plain sentences, clause-cited"
    )


class Receipt(SQLModel, table=True):
    """
    An immutable audit-trail entry secured by a SHA-256 hash chain.
    Each receipt links to the previous one, forming a tamper-evident log.
    """
    id: Union[int, None] = Field(default=None, primary_key=True)
    prev_hash: str = Field(default="0" * 64)
    hash: str = Field(index=True)
    event_type: str = Field(description="evidence_pass | obligation_created | etc.")
    obligation_id: Optional[int] = Field(default=None, foreign_key="obligation.id")
    broker_id: Optional[int] = Field(default=None, foreign_key="broker.id")
    actor: str = Field(default="system")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    summary: str = Field(description="1 plain sentence describing what happened")
    qr_path: str = Field(default="")
