from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class PlanResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    visit_limit: int | None
    duration_days: int
    price: int


class ClientBase(BaseModel):
    name: str
    phone: str


class ClientCreate(ClientBase):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=100)
    phone: str = Field(pattern=r"^\+?[0-9]{10,15}$")


class ClientResponse(ClientBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class MembershipCreate(BaseModel):
    plan_id: int = Field(gt=0)


class MembershipResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    client_id: int
    plan_id: int
    start_date: date
    end_date: date
    remaining_visits: int | None


class ClientDetailResponse(ClientResponse):
    active_membership: MembershipResponse | None = None


class VisitResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    membership_id: int
    visited_at: datetime


class VisitCreateResponse(VisitResponse):
    remaining_visits: int | None