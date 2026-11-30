"""FastAPI endpoints for Pharmacy Inventory, Billing, and Analytics."""

from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.schemas import (
    BillResponse,
    DailySalesResponse,
    MedicineCreate,
    MedicineResponse,
    MedicineRestock,
    SaleRequest,
    SalesSummaryResponse,
    StorageUnitCreate,
    StorageUnitResponse,
    SummaryPeriod,
)
from app.repositories.pharmacy_repo import PharmacyRepository
from app.services.pharmacy_service import DomainValidationError, PharmacyService

router = APIRouter(prefix="/api", tags=["Pharmacy"])


def get_service(db: Session = Depends(get_db)) -> PharmacyService:
    return PharmacyService(PharmacyRepository(db))


# --- Storage Units (Racks & Refrigerators) ---
@router.get("/storage-units", response_model=List[StorageUnitResponse])
def list_storage_units(service: PharmacyService = Depends(get_service)):
    return service.list_storage_units()


@router.post(
    "/storage-units",
    response_model=StorageUnitResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_storage_unit(
    payload: StorageUnitCreate, service: PharmacyService = Depends(get_service)
):
    try:
        return service.create_storage_unit(payload)
    except IntegrityError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Storage unit name or duplicate slot code already exists.",
        ) from exc


# --- Medicines ---
@router.get("/medicines", response_model=List[MedicineResponse])
def list_medicines(service: PharmacyService = Depends(get_service)):
    return service.list_medicines()


@router.post(
    "/medicines",
    response_model=MedicineResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_medicine(
    payload: MedicineCreate, service: PharmacyService = Depends(get_service)
):
    try:
        return service.add_medicine(payload)
    except DomainValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.post("/medicines/{medicine_id}/restock", response_model=MedicineResponse)
def restock_medicine(
    medicine_id: int,
    payload: MedicineRestock,
    service: PharmacyService = Depends(get_service),
):
    try:
        return service.restock_medicine(medicine_id, payload.quantity_to_add)
    except DomainValidationError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc


# --- Sales & Billing ---
@router.post("/sales", response_model=BillResponse, status_code=status.HTTP_201_CREATED)
def create_sale(
    payload: SaleRequest, service: PharmacyService = Depends(get_service)
):
    try:
        return service.process_sale(payload)
    except DomainValidationError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@router.get("/bills", response_model=List[BillResponse])
def list_bills(service: PharmacyService = Depends(get_service)):
    return service.list_bills()


# --- Analytics & Summaries ---
@router.get("/analytics/daily", response_model=DailySalesResponse)
def get_daily_sales(service: PharmacyService = Depends(get_service)):
    return service.get_daily_sales()


@router.get("/analytics/summary", response_model=SalesSummaryResponse)
def get_sales_summary(
    period: SummaryPeriod = Query(default=SummaryPeriod.DAY),
    service: PharmacyService = Depends(get_service),
):
    return service.get_sales_summary(period)
