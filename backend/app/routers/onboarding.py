"""
Onboarding router — the first thing the user sees.

POST /broker/onboard: Creates a broker from wizard answers and returns
their matching obligations as an initial checklist.
"""

from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from pydantic import BaseModel
from app.database import get_session
from app.models import Broker, Obligation

router = APIRouter(prefix="/broker", tags=["onboarding"])


class OnboardRequest(BaseModel):
    business_type: str  # "stockbroker"
    client_count_range: str  # "<1000" | "1000-50000" | "50000+"
    algo_trading: bool


class OnboardResponse(BaseModel):
    broker_id: int
    name: str
    obligation_count: int


@router.post("/onboard", response_model=OnboardResponse)
def onboard_broker(req: OnboardRequest, session: Session = Depends(get_session)):
    """
    Create a broker from onboarding wizard answers.
    Deterministic matching — no AI involved:
      - All obligations with "stockbroker" in applies_to
      - QSB-specific only if client_count >= 50000
      - Algo trading obligations only if algo_trading = true
    """
    # Map client count range to number
    count_map = {"<1000": 500, "1000-50000": 25000, "50000+": 75000}
    client_count = count_map.get(req.client_count_range, 25000)
    is_qsb = client_count >= 50000

    business_lines = ["equities"]
    if req.algo_trading:
        business_lines.append("algo_trading")

    broker = Broker(
        name=f"Demo {'QSB ' if is_qsb else ''}Stockbroker",
        is_qsb=is_qsb,
        client_count=client_count,
        business_lines=business_lines,
    )
    session.add(broker)
    session.commit()
    session.refresh(broker)

    # Count matching obligations (deterministic rules)
    obligations = session.exec(select(Obligation).where(Obligation.status == "active")).all()
    matching = _filter_obligations_for_broker(obligations, broker)

    return OnboardResponse(
        broker_id=broker.id,
        name=broker.name,
        obligation_count=len(matching),
    )


def _filter_obligations_for_broker(obligations: list[Obligation], broker: Broker) -> list[Obligation]:
    """
    Deterministic business rule: filter obligations to those relevant 
    to this broker's profile. No AI involved.
    """
    matched = []
    for ob in obligations:
        applies = ob.applies_to or []

        # Must apply to stockbrokers
        if "stockbroker" not in applies and "all" not in applies:
            continue

        # QSB-only obligations require QSB status
        if "qsb" in applies and not broker.is_qsb:
            continue

        # Algo trading obligations require algo business line
        if ob.category == "algo_trading" and "algo_trading" not in (broker.business_lines or []):
            continue

        matched.append(ob)

    return matched
