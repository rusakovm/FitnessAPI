from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Client


class ClientAlreadyExistsError(Exception):
    pass


class ClientNotFoundError(Exception):
    pass


def get_client(
    db: Session,
    client_id: int,
) -> Client:
    client = db.get(Client, client_id)

    if client is None:
        raise ClientNotFoundError("Клиент не найден")

    return client


def create_client(
    db: Session,
    name: str,
    phone: str,
) -> Client:
    statement = select(Client).where(Client.phone == phone)
    existing_client = db.scalar(statement)

    if existing_client is not None:
        raise ClientAlreadyExistsError(
            "Клиент с таким телефоном уже существует"
        )

    client = Client(
        name=name,
        phone=phone,
    )

    db.add(client)

    try:
        db.commit()

    except IntegrityError as exc:
        db.rollback()

        existing_client = db.scalar(statement)

        if existing_client is not None:
            raise ClientAlreadyExistsError(
                "Клиент с таким телефоном уже существует"
            ) from exc

        raise

    db.refresh(client)

    return client


def get_client_by_phone(
    db: Session,
    phone: str,
) -> Client:
    statement = select(Client).where(Client.phone == phone)
    client = db.scalar(statement)

    if client is None:
        raise ClientNotFoundError(
            "Клиент с таким телефоном не найден"
        )

    return client