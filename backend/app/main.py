from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import DataError

from .config import settings
from .database import Base, engine
from .routers import campaigns, customers, insights


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)  # creates missing tables; use Alembic for later schema changes
    yield


app = FastAPI(title="CampaignIQ API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",")],
    allow_methods=["*"],
    allow_headers=["Content-Type"],
)
# There is no login, so only answer requests addressed to this machine (blocks DNS rebinding).
app.add_middleware(TrustedHostMiddleware, allowed_hosts=[h.strip() for h in settings.allowed_hosts.split(",")])
for r in (campaigns, customers, insights):
    app.include_router(r.router)


@app.exception_handler(DataError)
def invalid_data(_: Request, __: DataError):
    # e.g. an ID too large for the column, or a NUL character in text
    return JSONResponse({"detail": "Invalid or out-of-range value"}, status_code=422)


@app.get("/api/health")
def health():
    return {"status": "ok"}
