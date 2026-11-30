"""Pydantic schemas for Pharmacy Inventory Management."""

from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field


class StorageUnitType(str, Enum):
    RACK = "RACK"
    REFRIGERATOR = "REFRIGERATOR"


class MedicineType(str, Enum):
    TABLET = "Tablet"
    CAPSULE = "Capsule"
    SYRUP = "Syrup"
    INJECTION = "Injection"
    INSULIN = "Insulin"
    OINTMENT = "Ointment"
    DROPS = "Drops"


class SummaryPeriod(str, Enum):
    DAY = "day"
    WEEK = "week"
    MONTH = "month"


class StorageUnitCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=60)
    unit_type: StorageUnitType
    slot_codes: List[str] = Field(..., min_length=1)


class SlotResponse(BaseModel):
    id: int
    storage_unit_id: int
    slot_code: str
    medicine_count: int = 0


class StorageUnitResponse(BaseModel):
    id: int
    name: str
    unit_type: StorageUnitType
    temperature_range: str
    slots: List[SlotResponse] = []


class MedicineCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    medicine_type: MedicineType
    requires_refrigeration: bool = False
    unit_price: float = Field(..., gt=0)
    quantity: int = Field(..., ge=0)
    low_stock_threshold: int = Field(default=10, ge=0)
    slot_id: int = Field(..., gt=0)


class MedicineRestock(BaseModel):
    quantity_to_add: int = Field(..., gt=0)


class MedicineUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    medicine_type: Optional[MedicineType] = None
    requires_refrigeration: Optional[bool] = None
    unit_price: Optional[float] = Field(default=None, gt=0)
    quantity: Optional[int] = Field(default=None, ge=0)
    low_stock_threshold: Optional[int] = Field(default=None, ge=0)
    slot_id: Optional[int] = Field(default=None, gt=0)


class SlotCreate(BaseModel):
    slot_code: str = Field(..., min_length=1, max_length=30)


class MedicineResponse(BaseModel):
    id: int
    name: str
    medicine_type: str
    requires_refrigeration: bool
    unit_price: float
    quantity: int
    low_stock_threshold: int
    slot_id: int
    slot_code: str
    storage_unit_name: str
    storage_unit_type: str


class SaleItemRequest(BaseModel):
    medicine_id: int = Field(..., gt=0)
    quantity: int = Field(..., gt=0)


class SaleRequest(BaseModel):
    items: List[SaleItemRequest] = Field(..., min_length=1)
    discount_percent: float = Field(default=0.0, ge=0.0, le=50.0)
    tax_percent: float = Field(default=5.0, ge=0.0, le=30.0)


class BillItemResponse(BaseModel):
    medicine_id: int
    medicine_name: str
    quantity: int
    unit_price: float
    line_total: float


class BillResponse(BaseModel):
    id: int
    bill_number: str
    subtotal: float
    discount_amount: float
    tax_amount: float
    total_amount: float
    created_at: str
    items: List[BillItemResponse]
    low_stock_alerts: List[str] = []


class MedicineSalesSummary(BaseModel):
    medicine_id: int
    medicine_name: str
    medicine_type: str
    total_quantity_sold: int
    total_revenue: float
    current_stock: int
    needs_restock: bool


class SalesSummaryResponse(BaseModel):
    period: SummaryPeriod
    total_revenue: float
    total_units_sold: int
    total_bills: int
    top_medicines: List[MedicineSalesSummary]


class DailySalesResponse(BaseModel):
    date: str
    total_revenue: float
    total_units_sold: int
    total_bills: int
    medicines_sold: List[MedicineSalesSummary]

