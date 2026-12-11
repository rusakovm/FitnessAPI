from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Plan


def get_plans(db: Session) -> list[Plan]:
    statement = select(Plan).order_by(Plan.id)
    result = db.scalars(statement)
    return list(result.all())