"""FastAPI application entry point for PharmaCare Inventory Management."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import SessionLocal, init_db
from app.routers.pharmacy_router import router as pharmacy_router
from app.seed import seed_if_empty


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_if_empty(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="PharmaCare Inventory & Billing API",
    description="Pharmacy inventory management with Rack & Refrigerator slots, billing, and sales analytics.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pharmacy_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}

