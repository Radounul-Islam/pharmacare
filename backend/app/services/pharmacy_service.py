"""Pharmacy Service coordinating storage, inventory, billing, and analytics."""

from datetime import datetime, timezone
from typing import List
from uuid import uuid4

from app.models.schemas import (
    BillItemResponse,
    BillResponse,
    DailySalesResponse,
    MedicineCreate,
    MedicineResponse,
    MedicineSalesSummary,
    MedicineUpdate,
    SaleRequest,
    SalesSummaryResponse,
    SlotResponse,
    StorageUnitCreate,
    StorageUnitResponse,
    StorageUnitType,
    SummaryPeriod,
)
from app.patterns.billing_decorator import (
    BaseBillCalculator,
    BillCalculator,
    DiscountDecorator,
    TaxDecorator,
)
from app.patterns.stock_observer import LowStockAlertObserver, StockSubject
from app.patterns.storage_factory import StorageUnitFactory
from app.patterns.summary_strategy import SalesSummaryContext
from app.repositories.pharmacy_repo import PharmacyRepository


class DomainValidationError(ValueError):
    """Raised when a domain rule is violated (e.g., cold-chain mismatch or insufficient stock)."""


class PharmacyService:
    """Application service orchestrating repository operations and design patterns."""

    def __init__(self, repo: PharmacyRepository) -> None:
        self.repo = repo
        # DESIGN PATTERN: Observer (Behavioral) - attach low-stock alert observer
        self.stock_subject = StockSubject()
        self.stock_subject.attach(LowStockAlertObserver())

    # --- Storage Units ---
    def create_storage_unit(self, payload: StorageUnitCreate) -> StorageUnitResponse:
        # DESIGN PATTERN: Factory Method (Creational) - create Rack or Refrigerator spec
        spec = StorageUnitFactory.create_unit(payload.unit_type)
        unit = self.repo.create_storage_unit(
            name=payload.name.strip(),
            unit_type=spec.unit_type.value,
            temperature_range=spec.temperature_range,
            slot_codes=[c.strip() for c in payload.slot_codes],
        )
        return self._to_storage_unit_response(unit)

    def list_storage_units(self) -> List[StorageUnitResponse]:
        units = self.repo.list_storage_units()
        return [self._to_storage_unit_response(u) for u in units]

    def delete_storage_unit(self, unit_id: int) -> None:
        unit = self.repo.get_storage_unit(unit_id)
        if unit is None:
            raise DomainValidationError(f"Storage unit id {unit_id} not found")
        has_medicines = any(len(s.medicines) > 0 for s in unit.slots)
        if has_medicines:
            raise DomainValidationError(
                f"Cannot remove '{unit.name}' while its slots still contain medicines. Remove or move medicines first."
            )
        self.repo.delete_storage_unit(unit)

    def add_slot_to_unit(self, unit_id: int, slot_code: str) -> SlotResponse:
        unit = self.repo.get_storage_unit(unit_id)
        if unit is None:
            raise DomainValidationError(f"Storage unit id {unit_id} not found")
        slot = self.repo.add_slot(unit_id, slot_code.strip())
        return SlotResponse(
            id=slot.id,
            storage_unit_id=slot.storage_unit_id,
            slot_code=slot.slot_code,
            medicine_count=0,
        )

    def delete_slot(self, slot_id: int) -> None:
        slot = self.repo.get_slot_with_unit(slot_id)
        if slot is None:
            raise DomainValidationError(f"Slot id {slot_id} not found")
        if len(slot.medicines) > 0:
            raise DomainValidationError(
                f"Cannot remove slot '{slot.slot_code}' because it still contains medicines."
            )
        self.repo.delete_slot(slot)

    # --- Medicines ---
    def add_medicine(self, payload: MedicineCreate) -> MedicineResponse:
        slot = self.repo.get_slot_with_unit(payload.slot_id)
        if slot is None:
            raise DomainValidationError(f"Slot id {payload.slot_id} not found")

        # DESIGN PATTERN: Factory Method (Creational) - validate cold-chain compatibility
        unit_type = StorageUnitType(slot.storage_unit.unit_type)
        spec = StorageUnitFactory.create_unit(unit_type)
        if not spec.can_store(payload.requires_refrigeration):
            raise DomainValidationError(
                f"'{payload.name}' requires refrigeration and cannot be placed in "
                f"{slot.storage_unit.name} ({spec.temperature_range}). Please select a Refrigerator slot."
            )

        med = self.repo.create_medicine(
            name=payload.name.strip(),
            medicine_type=payload.medicine_type.value,
            requires_refrigeration=payload.requires_refrigeration,
            unit_price=payload.unit_price,
            quantity=payload.quantity,
            low_stock_threshold=payload.low_stock_threshold,
            slot_id=payload.slot_id,
        )
        return self._to_medicine_response(med)

    def list_medicines(
        self, query: str | None = None, medicine_type: str | None = None
    ) -> List[MedicineResponse]:
        return [
            self._to_medicine_response(m)
            for m in self.repo.list_medicines(query=query, medicine_type=medicine_type)
        ]

    def restock_medicine(self, medicine_id: int, quantity_to_add: int) -> MedicineResponse:
        if quantity_to_add <= 0:
            raise DomainValidationError("Restock quantity must be positive")
        med = self.repo.get_medicine(medicine_id)
        if med is None:
            raise DomainValidationError(f"Medicine id {medicine_id} not found")
        updated = self.repo.update_medicine_stock(med, med.quantity + quantity_to_add)
        return self._to_medicine_response(updated)

    def update_medicine(self, medicine_id: int, payload: MedicineUpdate) -> MedicineResponse:
        med = self.repo.get_medicine(medicine_id)
        if med is None:
            raise DomainValidationError(f"Medicine id {medicine_id} not found")

        target_slot_id = payload.slot_id if payload.slot_id is not None else med.slot_id
        target_requires_fridge = (
            payload.requires_refrigeration
            if payload.requires_refrigeration is not None
            else med.requires_refrigeration
        )
        slot = self.repo.get_slot_with_unit(target_slot_id)
        if slot is None:
            raise DomainValidationError(f"Slot id {target_slot_id} not found")

        # DESIGN PATTERN: Factory Method (Creational) - validate cold-chain compatibility on update
        spec = StorageUnitFactory.create_unit(StorageUnitType(slot.storage_unit.unit_type))
        if not spec.can_store(target_requires_fridge):
            raise DomainValidationError(
                f"'{payload.name or med.name}' requires refrigeration and cannot be placed in "
                f"{slot.storage_unit.name} ({spec.temperature_range}). Please select a Refrigerator slot."
            )

        updates = {}
        if payload.name is not None:
            updates["name"] = payload.name.strip()
        if payload.medicine_type is not None:
            updates["medicine_type"] = payload.medicine_type.value
        if payload.requires_refrigeration is not None:
            updates["requires_refrigeration"] = payload.requires_refrigeration
        if payload.unit_price is not None:
            updates["unit_price"] = payload.unit_price
        if payload.quantity is not None:
            updates["quantity"] = payload.quantity
        if payload.low_stock_threshold is not None:
            updates["low_stock_threshold"] = payload.low_stock_threshold
        if payload.slot_id is not None:
            updates["slot_id"] = payload.slot_id

        updated = self.repo.update_medicine(med, updates)
        return self._to_medicine_response(updated)

    def delete_medicine(self, medicine_id: int) -> None:
        med = self.repo.get_medicine(medicine_id)
        if med is None:
            raise DomainValidationError(f"Medicine id {medicine_id} not found")
        if len(med.bill_items) > 0:
            raise DomainValidationError(
                f"Cannot remove '{med.name}' because it has existing sales/bill history. Update its quantity to 0 instead."
            )
        self.repo.delete_medicine(med)

    # --- Selling & Billing ---
    def process_sale(self, payload: SaleRequest) -> BillResponse:
        line_items: List[dict] = []
        medicines_to_update = []
        raw_subtotal = 0.0

        for req_item in payload.items:
            med = self.repo.get_medicine(req_item.medicine_id)
            if med is None:
                raise DomainValidationError(f"Medicine id {req_item.medicine_id} not found")
            if med.quantity < req_item.quantity:
                raise DomainValidationError(
                    f"Insufficient stock for '{med.name}': requested {req_item.quantity}, available {med.quantity}"
                )
            line_total = round(med.unit_price * req_item.quantity, 2)
            raw_subtotal += line_total
            line_items.append(
                {
                    "medicine_id": med.id,
                    "medicine_name": med.name,
                    "quantity": req_item.quantity,
                    "unit_price": med.unit_price,
                    "line_total": line_total,
                }
            )
            medicines_to_update.append((med, med.quantity - req_item.quantity))

        # DESIGN PATTERN: Decorator (Structural) - compose BaseBill + Discount + Tax
        calculator: BillCalculator = BaseBillCalculator(raw_subtotal)
        if payload.discount_percent > 0:
            calculator = DiscountDecorator(calculator, payload.discount_percent)
        if payload.tax_percent > 0:
            calculator = TaxDecorator(calculator, payload.tax_percent)
        breakdown = calculator.calculate()

        # Deduct stock and collect low-stock observer alerts
        alerts: List[str] = []
        for med, new_qty in medicines_to_update:
            self.repo.update_medicine_stock(med, new_qty)
            # DESIGN PATTERN: Observer (Behavioral) - notify observers of stock drop
            alerts.extend(
                self.stock_subject.notify(med.name, new_qty, med.low_stock_threshold)
            )

        bill_number = f"BILL-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{uuid4().hex[:6].upper()}"
        bill = self.repo.create_bill(
            bill_number=bill_number,
            subtotal=breakdown.subtotal,
            discount_amount=breakdown.discount_amount,
            tax_amount=breakdown.tax_amount,
            total_amount=breakdown.total_amount,
            items_data=line_items,
        )

        return self._to_bill_response(bill, alerts)

    def list_bills(self) -> List[BillResponse]:
        return [self._to_bill_response(b, []) for b in self.repo.list_bills()]

    # --- Analytics & Summaries ---
    def get_sales_summary(self, period: SummaryPeriod) -> SalesSummaryResponse:
        # DESIGN PATTERN: Strategy (Behavioral) - select day/week/month strategy
        strategy = SalesSummaryContext.get_strategy(period)
        start_dt = strategy.get_start_datetime()
        total_revenue, total_bills, rows = self.repo.get_sales_aggregation(start_dt)
        summaries = [MedicineSalesSummary(**r) for r in rows]
        total_units = sum(s.total_quantity_sold for s in summaries)
        return SalesSummaryResponse(
            period=strategy.period(),
            total_revenue=total_revenue,
            total_units_sold=total_units,
            total_bills=total_bills,
            top_medicines=summaries,
        )

    def get_daily_sales(self) -> DailySalesResponse:
        summary = self.get_sales_summary(SummaryPeriod.DAY)
        today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        return DailySalesResponse(
            date=today_str,
            total_revenue=summary.total_revenue,
            total_units_sold=summary.total_units_sold,
            total_bills=summary.total_bills,
            medicines_sold=summary.top_medicines,
        )

    # --- Mappers ---
    @staticmethod
    def _to_storage_unit_response(unit) -> StorageUnitResponse:
        return StorageUnitResponse(
            id=unit.id,
            name=unit.name,
            unit_type=StorageUnitType(unit.unit_type),
            temperature_range=unit.temperature_range,
            slots=[
                SlotResponse(
                    id=s.id,
                    storage_unit_id=s.storage_unit_id,
                    slot_code=s.slot_code,
                    medicine_count=len(s.medicines),
                )
                for s in unit.slots
            ],
        )

    @staticmethod
    def _to_medicine_response(med) -> MedicineResponse:
        return MedicineResponse(
            id=med.id,
            name=med.name,
            medicine_type=med.medicine_type,
            requires_refrigeration=med.requires_refrigeration,
            unit_price=med.unit_price,
            quantity=med.quantity,
            low_stock_threshold=med.low_stock_threshold,
            slot_id=med.slot_id,
            slot_code=med.slot.slot_code,
            storage_unit_name=med.slot.storage_unit.name,
            storage_unit_type=med.slot.storage_unit.unit_type,
        )

    @staticmethod
    def _to_bill_response(bill, alerts: List[str]) -> BillResponse:
        return BillResponse(
            id=bill.id,
            bill_number=bill.bill_number,
            subtotal=bill.subtotal,
            discount_amount=bill.discount_amount,
            tax_amount=bill.tax_amount,
            total_amount=bill.total_amount,
            created_at=bill.created_at.isoformat() if bill.created_at else "",
            items=[
                BillItemResponse(
                    medicine_id=i.medicine_id,
                    medicine_name=i.medicine_name,
                    quantity=i.quantity,
                    unit_price=i.unit_price,
                    line_total=i.line_total,
                )
                for i in bill.items
            ],
            low_stock_alerts=alerts,
        )

