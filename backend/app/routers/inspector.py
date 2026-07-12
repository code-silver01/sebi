"""
Inspector router — Ask & Quiz chat modes.

POST /inspector/ask: Free-text Q&A grounded in obligations (clause-cited).
POST /inspector/quiz: Generate a scenario question from a random obligation.
POST /inspector/grade: Grade a user's quiz answer.
"""

import random
from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.database import get_session
from app.models import Obligation, Broker
from app.llm_client import ask_question, generate_quiz, grade_quiz
from app.routers.onboarding import _filter_obligations_for_broker

router = APIRouter(prefix="/inspector", tags=["inspector"])


class AskRequest(BaseModel):
    broker_id: int
    question: str


class QuizRequest(BaseModel):
    broker_id: int


class GradeRequest(BaseModel):
    obligation_id: int
    question: str
    expected_answer: str
    user_answer: str
    clause_ref: str


@router.post("/ask")
def ask(req: AskRequest, session: Session = Depends(get_session)):
    """
    Answer a free-text question grounded ONLY in ingested obligations.
    Always cites clause references in the answer.
    """
    broker = session.get(Broker, req.broker_id)
    if not broker:
        return {"error": "Broker not found"}

    obligations = session.exec(
        select(Obligation).where(Obligation.status == "active")
    ).all()
    relevant = _filter_obligations_for_broker(obligations, broker)

    context = [
        {
            "clause_ref": ob.clause_ref,
            "title": ob.title,
            "plain_summary": ob.plain_summary,
            "what_to_do": ob.what_to_do,
            "category": ob.category,
        }
        for ob in relevant
    ]

    answer = ask_question(req.question, context)

    return {"answer": answer}


@router.post("/quiz")
def quiz(req: QuizRequest, session: Session = Depends(get_session)):
    """
    Generate a scenario question from a random active obligation.
    The user will answer, then call /grade to get feedback.
    """
    broker = session.get(Broker, req.broker_id)
    if not broker:
        return {"error": "Broker not found"}

    obligations = session.exec(
        select(Obligation).where(Obligation.status == "active")
    ).all()
    relevant = _filter_obligations_for_broker(obligations, broker)

    if not relevant:
        return {"error": "No obligations found for this broker."}

    chosen = random.choice(relevant)
    quiz_data = generate_quiz({
        "clause_ref": chosen.clause_ref,
        "title": chosen.title,
        "plain_summary": chosen.plain_summary,
        "what_to_do": chosen.what_to_do,
    })

    return {
        "obligation_id": chosen.id,
        "question": quiz_data.get("question", ""),
        "expected_answer": quiz_data.get("expected_answer", ""),
        "clause_ref": quiz_data.get("clause_ref", chosen.clause_ref),
    }


@router.post("/grade")
def grade(req: GradeRequest, session: Session = Depends(get_session)):
    """
    Grade a user's quiz answer. Returns pass/fail + one-sentence explanation
    citing the real rule.
    """
    result = grade_quiz(
        question=req.question,
        expected_answer=req.expected_answer,
        user_answer=req.user_answer,
        clause_ref=req.clause_ref,
    )

    return {
        "verdict": result.get("verdict", "fail"),
        "explanation": result.get("explanation", ""),
    }
