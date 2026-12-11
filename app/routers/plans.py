from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Plan
from app.schemas import PlanResponse
from app.services import plans


router = APIRouter(
    prefix="/plans",
    tags=["Plans"],
)


@router.get(
    "",
    response_model=list[PlanResponse],
    status_code=200,
)
def get_plans(
    db: Session = Depends(get_db),
) -> list[Plan]:
    return plans.get_plans(db)