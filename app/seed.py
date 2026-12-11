from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Plan


def seed_plans(db: Session) -> None:
    plans = [
        Plan(
            id=1,
            name="Разовое",
            visit_limit=1,
            duration_days=7,
            price=1000,
        ),
        Plan(
            id=2,
            name="8 занятий",
            visit_limit=8,
            duration_days=30,
            price=6000,
        ),
        Plan(
            id=3,
            name="Безлимит",
            visit_limit=None,
            duration_days=30,
            price=9000,
        ),
    ]

    statement = select(Plan.id)
    existing_ids = set(db.scalars(statement).all())

    for plan in plans:
        if plan.id not in existing_ids:
            db.add(plan)

    db.commit()