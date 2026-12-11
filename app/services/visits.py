from datetime import datetime

from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models import Membership, Visit
from app.services import memberships


class NoActiveMembershipError(Exception):
    pass


def create_visit(
    db: Session,
    client_id: int,
) -> tuple[Visit, int | None]:
    try:
        db.execute(text("BEGIN IMMEDIATE"))

        now = datetime.now()
        today = now.date()

        membership = memberships.get_active_membership(
            db,
            client_id,
            today,
        )

        if membership is None:
            raise NoActiveMembershipError(
                "Нет активного абонемента"
            )

        membership.consume_visit(today)

        remaining_visits = membership.remaining_visits

        visit = Visit(
            membership_id=membership.id,
            visited_at=now,
        )

        db.add(visit)
        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(visit)

    return visit, remaining_visits


def get_visits(
    db: Session,
    client_id: int,
) -> list[Visit]:
    statement = (
        select(Visit)
        .join(Membership)
        .where(Membership.client_id == client_id)
        .order_by(Visit.visited_at.desc(), Visit.id.desc())
    )

    return list(db.scalars(statement).all())