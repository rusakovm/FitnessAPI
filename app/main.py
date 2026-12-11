from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, SessionLocal, engine
from app.routers import clients, plans
from app.seed import seed_plans


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        seed_plans(db)

    yield


app = FastAPI(
    title="Fitness API",
    lifespan=lifespan,
)

app.include_router(plans.router)
app.include_router(clients.router)