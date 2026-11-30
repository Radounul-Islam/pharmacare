"""SQLAlchemy ORM Repository for Pharmacy Inventory, Billing, and Analytics."""

from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models.orm_models import Bill, BillItem, Medicine, Slot, StorageUnit


class PharmacyRepository:
    """Encapsulates all SQLAlchemy ORM queries and mutations."""

    def __init__(self, db: Session) -> None:
        self.db = db

    # --- Storage Units & Slots ---
    def create_storage_unit(
        self, name: str, unit_type: str, temperature_range: str, slot_codes: List[str]
    ) -> StorageUnit:
        unit = StorageUnit(
            name=name,
            unit_type=unit_type,
            temperature_range=temperature_range,
        )
        for code in slot_codes:
            unit.slots.append(Slot(slot_code=code))
        self.db.add(unit)
        self.db.commit()
        self.db.refresh(unit)
        return unit

    def list_storage_units(self) -> List[StorageUnit]:
        return (
            self.db.query(StorageUnit)
            .options(joinedload(StorageUnit.slots).joinedload(Slot.medicines))
            .order_by(StorageUnit.unit_type, StorageUnit.name)
            .all()
        )

    def get_slot_with_unit(self, slot_id: int) -> Optional[Slot]:
        return (
            self.db.query(Slot)
            .options(joinedload(Slot.storage_unit), joinedload(Slot.medicines))
            .filter(Slot.id == slot_id)
            .first()
        )

    def get_storage_unit(self, unit_id: int) -> Optional[StorageUnit]:
        return (
            self.db.query(StorageUnit)
            .options(joinedload(StorageUnit.slots).joinedload(Slot.medicines))
            .filter(StorageUnit.id == unit_id)
            .first()
        )

    def delete_storage_unit(self, unit: StorageUnit) -> None:
        self.db.delete(unit)
        self.db.commit()

    def add_slot(self, unit_id: int, slot_code: str) -> Slot:
        slot = Slot(storage_unit_id=unit_id, slot_code=slot_code)
        self.db.add(slot)
        self.db.commit()
        self.db.refresh(slot)
        return slot

    def delete_slot(self, slot: Slot) -> None:
        self.db.delete(slot)
        self.db.commit()

    # --- Medicines ---
    def create_medicine(
        self,
        name: str,
        medicine_type: str,
        requires_refrigeration: bool,
        unit_price: float,
        quantity: int,
        low_stock_threshold: int,
        slot_id: int,
    ) -> Medicine:
        med = Medicine(
            name=name,
            medicine_type=medicine_type,
            requires_refrigeration=requires_refrigeration,
            unit_price=unit_price,
            quantity=quantity,
            low_stock_threshold=low_stock_threshold,
            slot_id=slot_id,
        )
        self.db.add(med)
        self.db.commit()
        self.db.refresh(med)
        return self.get_medicine(med.id)  # type: ignore[return-value]

    def list_medicines(
        self, query: Optional[str] = None, medicine_type: Optional[str] = None
    ) -> List[Medicine]:
        q = self.db.query(Medicine).options(
            joinedload(Medicine.slot).joinedload(Slot.storage_unit)
        )
        if query:
            pattern = f"%{query.strip()}%"
            q = q.filter(Medicine.name.ilike(pattern))
        if medicine_type:
            q = q.filter(Medicine.medicine_type == medicine_type)
        return q.order_by(Medicine.name).all()

    def get_medicine(self, medicine_id: int) -> Optional[Medicine]:
        return (
            self.db.query(Medicine)
            .options(joinedload(Medicine.slot).joinedload(Slot.storage_unit))
            .filter(Medicine.id == medicine_id)
            .first()
        )

    def update_medicine_stock(self, medicine: Medicine, new_quantity: int) -> Medicine:
        medicine.quantity = new_quantity
        self.db.commit()
        self.db.refresh(medicine)
        return medicine

    def update_medicine(self, medicine: Medicine, updates: dict) -> Medicine:
        for key, value in updates.items():
            setattr(medicine, key, value)
        self.db.commit()
        self.db.refresh(medicine)
        return self.get_medicine(medicine.id)  # type: ignore[return-value]

    def delete_medicine(self, medicine: Medicine) -> None:
        self.db.delete(medicine)
        self.db.commit()

    # --- Billing ---
    def create_bill(
        self,
        bill_number: str,
        subtotal: float,
        discount_amount: float,
        tax_amount: float,
        total_amount: float,
        items_data: List[dict],
    ) -> Bill:
        bill = Bill(
            bill_number=bill_number,
            subtotal=subtotal,
            discount_amount=discount_amount,
            tax_amount=tax_amount,
            total_amount=total_amount,
        )
        for item in items_data:
            bill.items.append(
                BillItem(
                    medicine_id=item["medicine_id"],
                    medicine_name=item["medicine_name"],
                    quantity=item["quantity"],
                    unit_price=item["unit_price"],
                    line_total=item["line_total"],
                )
            )
        self.db.add(bill)
        self.db.commit()
        self.db.refresh(bill)
        return bill

    def list_bills(self, limit: int = 50) -> List[Bill]:
        return (
            self.db.query(Bill)
            .options(joinedload(Bill.items))
            .order_by(Bill.created_at.desc(), Bill.id.desc())
            .limit(limit)
            .all()
        )

    # --- Analytics ---
    def get_sales_aggregation(
        self, start_dt: datetime
    ) -> Tuple[float, int, List[dict]]:
        """Aggregate bill totals and per-medicine sales since start_dt."""
        bills_agg = (
            self.db.query(
                func.coalesce(func.sum(Bill.total_amount), 0.0),
                func.count(Bill.id),
            )
            .filter(Bill.created_at >= start_dt)
            .first()
        )
        total_revenue = float(bills_agg[0] or 0.0) if bills_agg else 0.0
        total_bills = int(bills_agg[1] or 0) if bills_agg else 0

        rows = (
            self.db.query(
                Medicine.id.label("medicine_id"),
                Medicine.name.label("medicine_name"),
                Medicine.medicine_type.label("medicine_type"),
                Medicine.quantity.label("current_stock"),
                Medicine.low_stock_threshold.label("low_stock_threshold"),
                func.sum(BillItem.quantity).label("total_quantity_sold"),
                func.sum(BillItem.line_total).label("total_revenue"),
            )
            .join(BillItem, BillItem.medicine_id == Medicine.id)
            .join(Bill, Bill.id == BillItem.bill_id)
            .filter(Bill.created_at >= start_dt)
            .group_by(Medicine.id)
            .order_by(func.sum(BillItem.quantity).desc())
            .all()
        )

        med_summaries = [
            {
                "medicine_id": r.medicine_id,
                "medicine_name": r.medicine_name,
                "medicine_type": r.medicine_type,
                "total_quantity_sold": int(r.total_quantity_sold),
                "total_revenue": round(float(r.total_revenue), 2),
                "current_stock": int(r.current_stock),
                "needs_restock": int(r.current_stock) <= int(r.low_stock_threshold),
            }
            for r in rows
        ]
        return round(total_revenue, 2), total_bills, med_summaries

