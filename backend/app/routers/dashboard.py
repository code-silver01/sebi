"""
Dashboard router — home screen data.

GET /broker/{id}/dashboard: Returns 6 category tiles with color status,
compliance score, and streak counter.
All logic is deterministic — no AI involved.
"""

from datetime import date, datetime, timedelta
from fastapi import APIRouter, Depends
from sqlmodel import Session, select
from app.database import get_session
from app.models import Obligation, Broker, Evidence, Receipt
from app.categories import CATEGORIES, get_category_label, get_category_icon
from app.routers.onboarding import _filter_obligations_for_broker

router = APIRouter(prefix="/broker", tags=["dashboard"])


@router.get("/{broker_id}/dashboard")
def get_dashboard(broker_id: int, session: Session = Depends(get_session)):
    """
    Dashboard data for a broker.
    
    Tile color logic (deterministic):
      🟢 Green: all obligations in category are Verified
      🟡 Yellow: some verified, none overdue  
      🔴 Red: any obligation in category is overdue
    
    Compliance Score: (verified / total_active) * 100
    Streak: consecutive days with zero overdue items
    """
    broker = session.get(Broker, broker_id)
    if not broker:
        return {"error": "Broker not found"}

    today = date.today()

    # Get matching obligations
    all_obligations = session.exec(
        select(Obligation).where(Obligation.status == "active")
    ).all()
    obligations = _filter_obligations_for_broker(all_obligations, broker)

    # Build category tiles
    tiles = []
    total_verified = 0
    total_active = 0

    for cat_key, cat_info in CATEGORIES.items():
        cat_obligations = [ob for ob in obligations if ob.category == cat_key]

        if not cat_obligations:
            tiles.append({
                "category": cat_key,
                "label": cat_info["label"],
                "icon": cat_info["icon"],
                "color": "green",
                "status_line": "No requirements for your business",
                "verified": 0,
                "overdue": 0,
                "pending": 0,
                "total": 0,
            })
            continue

        verified = 0
        overdue = 0
        pending = 0

        for ob in cat_obligations:
            total_active += 1
            evidence = session.exec(
                select(Evidence)
                .where(
                    Evidence.obligation_id == ob.id,
                    Evidence.broker_id == broker_id,
                    Evidence.verdict == "pass",
                )
            ).first()

            if evidence:
                verified += 1
                total_verified += 1
            elif ob.deadline and ob.deadline < today:
                overdue += 1
            else:
                pending += 1

        # Determine color
        if overdue > 0:
            color = "red"
            # Find earliest overdue deadline
            overdue_obs = [
                ob for ob in cat_obligations
                if ob.deadline and ob.deadline < today
                and not session.exec(
                    select(Evidence).where(
                        Evidence.obligation_id == ob.id,
                        Evidence.broker_id == broker_id,
                        Evidence.verdict == "pass",
                    )
                ).first()
            ]
            earliest = min((ob.deadline for ob in overdue_obs), default=today)
            status_line = f"{overdue} overdue item{'s' if overdue > 1 else ''}, due {earliest.strftime('%b %d, %Y')}"
        elif verified == len(cat_obligations):
            color = "green"
            status_line = "All items verified"
        else:
            color = "yellow"
            status_line = f"{pending} item{'s' if pending > 1 else ''} pending"

        tiles.append({
            "category": cat_key,
            "label": cat_info["label"],
            "icon": cat_info["icon"],
            "color": color,
            "status_line": status_line,
            "verified": verified,
            "overdue": overdue,
            "pending": pending,
            "total": len(cat_obligations),
        })

    # Compliance score
    score = round((total_verified / total_active * 100) if total_active > 0 else 100)

    # Streak: consecutive days with zero overdue (simplified for demo)
    streak = _compute_streak(session, broker_id, obligations, today)

    return {
        "broker_id": broker_id,
        "broker_name": broker.name,
        "compliance_score": score,
        "streak_days": streak,
        "tiles": tiles,
        "total_active": total_active,
        "total_verified": total_verified,
    }


def _compute_streak(
    session: Session,
    broker_id: int,
    obligations: list[Obligation],
    today: date,
) -> int:
    """
    Compute streak = consecutive days ending today with zero overdue items.
    Simplified: count backwards from today until we find a day when
    an obligation went overdue without being verified.
    """
    # Get all pass evidence timestamps
    pass_evidence = session.exec(
        select(Evidence).where(
            Evidence.broker_id == broker_id,
            Evidence.verdict == "pass",
        )
    ).all()

    pass_dates = {
        e.obligation_id: e.submitted_at.date() if isinstance(e.submitted_at, datetime) else e.submitted_at
        for e in pass_evidence
    }

    # Check each day going backwards
    streak = 0
    for days_ago in range(365):  # max 1 year
        check_date = today - timedelta(days=days_ago)

        has_overdue = False
        for ob in obligations:
            if ob.deadline and ob.deadline < check_date:
                # Was this verified before check_date?
                verified_date = pass_dates.get(ob.id)
                if not verified_date or verified_date > check_date:
                    has_overdue = True
                    break

        if has_overdue:
            break
        streak += 1

    return streak
