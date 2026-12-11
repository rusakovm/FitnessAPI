from datetime import date, timedelta

from sqlalchemy import or_, select, text
from sqlalchemy.orm import Session

from app.models import Membership, Plan
from app.services import clients


class PlanNotFoundError(Exception):
    pass


class ActiveMembershipExistsError(Exception):
    pass


def get_active_membership(
    db: Session,
    client_id: int,
    on_date: date | None = None,
) -> Membership | None:
    today = on_date if on_date is not None else date.today()

    statement = select(Membership).where(
        Membership.client_id == client_id,
        Membership.start_date <= today,
        Membership.end_date >= today,
        or_(
            Membership.remaining_visits > 0,
            Membership.remaining_visits.is_(None),
        ),
    )

    return db.scalar(statement)


def create_membership(
    db: Session,
    client_id: int,
    plan_id: int,
) -> Membership:
    try:
        db.execute(text("BEGIN IMMEDIATE"))

        today = date.today()

        clients.get_client(db, client_id)
        plan = db.get(Plan, plan_id)

        if plan is None:
            raise PlanNotFoundError("Тариф не найден")

        active_membership = get_active_membership(
            db,
            client_id,
            today,
        )

        if active_membership is not None:
            raise ActiveMembershipExistsError(
                "У клиента уже есть активный абонемент"
            )

        membership = Membership(
            client_id=client_id,
            plan_id=plan_id,
            start_date=today,
            end_date=today + timedelta(days=plan.duration_days),
            remaining_visits=plan.visit_limit,
        )

        db.add(membership)
        db.commit()

    except Exception:
        db.rollback()
        raise

    db.refresh(membership)

    return membership