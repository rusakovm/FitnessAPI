from datetime import date, datetime

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Plan(Base):
    __tablename__ = "plans"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    visit_limit: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    duration_days: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    price: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    memberships: Mapped[list["Membership"]] = relationship(
        back_populates="plan",
    )

    __table_args__ = (
        CheckConstraint(
            "duration_days > 0",
            name="ck_plan_duration_positive",
        ),
        CheckConstraint(
            "price >= 0",
            name="ck_plan_price_non_negative",
        ),
        CheckConstraint(
            "visit_limit IS NULL OR visit_limit > 0",
            name="ck_plan_visit_limit_positive",
        ),
    )


class Client(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    phone: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        unique=True,
    )

    memberships: Mapped[list["Membership"]] = relationship(
        back_populates="client",
    )


class Membership(Base):
    __tablename__ = "memberships"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    client_id: Mapped[int] = mapped_column(
        ForeignKey("clients.id"),
        nullable=False,
    )

    plan_id: Mapped[int] = mapped_column(
        ForeignKey("plans.id"),
        nullable=False,
    )

    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
        default=date.today,
    )

    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False,
    )

    remaining_visits: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    client: Mapped["Client"] = relationship(
        back_populates="memberships",
    )

    plan: Mapped["Plan"] = relationship(
        back_populates="memberships",
    )

    visits: Mapped[list["Visit"]] = relationship(
        back_populates="membership",
    )

    __table_args__ = (
        CheckConstraint(
            "remaining_visits IS NULL OR remaining_visits >= 0",
            name="ck_membership_visits_non_negative",
        ),
        CheckConstraint(
            "end_date >= start_date",
            name="ck_membership_dates_valid",
        ),
    )

    def is_unlimited(self) -> bool:
        return self.remaining_visits is None

    def is_expired(self, on_date: date) -> bool:
        return self.end_date < on_date

    def is_active(self, on_date: date) -> bool:
        if on_date < self.start_date:
            return False

        if self.is_expired(on_date):
            return False

        if self.remaining_visits is None:
            return True

        return self.remaining_visits > 0

    def consume_visit(self, on_date: date) -> None:
        if not self.is_active(on_date):
            raise ValueError("Нет активного абонемента")

        if self.remaining_visits is not None:
            self.remaining_visits -= 1


class Visit(Base):
    __tablename__ = "visits"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
    )

    visited_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.now,
    )

    membership_id: Mapped[int] = mapped_column(
        ForeignKey("memberships.id"),
        nullable=False,
    )

    membership: Mapped["Membership"] = relationship(
        back_populates="visits",
    )