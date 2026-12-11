from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Client, Membership, Visit
from app.schemas import (
    ClientCreate,
    ClientDetailResponse,
    ClientResponse,
    MembershipCreate,
    MembershipResponse,
    VisitCreateResponse,
    VisitResponse,
)
from app.services import clients, memberships, visits


router = APIRouter(
    prefix="/clients",
    tags=["Clients"],
)


@router.get(
    "/{client_id}",
    response_model=ClientDetailResponse,
    status_code=200,
)
def get_client(
    client_id: int,
    db: Session = Depends(get_db),
) -> ClientDetailResponse:
    try:
        client = clients.get_client(db, client_id)

    except clients.ClientNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    membership = memberships.get_active_membership(db, client_id)

    return ClientDetailResponse(
        id=client.id,
        name=client.name,
        phone=client.phone,
        active_membership=(
            MembershipResponse.model_validate(membership)
            if membership is not None
            else None
        ),
    )


@router.post(
    "",
    response_model=ClientResponse,
    status_code=201,
)
def create_client(
    data: ClientCreate,
    db: Session = Depends(get_db),
) -> Client:
    try:
        return clients.create_client(
            db=db,
            name=data.name,
            phone=data.phone,
        )

    except clients.ClientAlreadyExistsError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc


@router.post(
    "/{client_id}/memberships",
    response_model=MembershipResponse,
    status_code=201,
)
def create_membership(
    client_id: int,
    data: MembershipCreate,
    db: Session = Depends(get_db),
) -> Membership:
    try:
        return memberships.create_membership(
            db,
            client_id,
            data.plan_id,
        )

    except (
        clients.ClientNotFoundError,
        memberships.PlanNotFoundError,
    ) as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except memberships.ActiveMembershipExistsError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc


@router.post(
    "/{client_id}/visits",
    response_model=VisitCreateResponse,
    status_code=201,
)
def create_visit(
    client_id: int,
    db: Session = Depends(get_db),
) -> VisitCreateResponse:
    try:
        visit, remaining_visits = visits.create_visit(
            db,
            client_id,
        )

        return VisitCreateResponse(
            id=visit.id,
            membership_id=visit.membership_id,
            visited_at=visit.visited_at,
            remaining_visits=remaining_visits,
        )

    except visits.NoActiveMembershipError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc


@router.get(
    "/{client_id}/visits",
    response_model=list[VisitResponse],
    status_code=200,
)
def get_visits(
    client_id: int,
    db: Session = Depends(get_db),
) -> list[Visit]:
    return visits.get_visits(db, client_id)


@router.get(
    "",
    response_model=ClientResponse,
    status_code=200,
)
def get_client_by_phone(
    phone: str,
    db: Session = Depends(get_db),
) -> Client:
    try:
        return clients.get_client_by_phone(db, phone)

    except clients.ClientNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc