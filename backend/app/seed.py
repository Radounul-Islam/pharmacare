"""Initial seed data for Racks, Refrigerators, and sample Medicines."""

from sqlalchemy.orm import Session

from app.models.orm_models import Medicine, Slot, StorageUnit
from app.models.schemas import StorageUnitType
from app.patterns.storage_factory import StorageUnitFactory


def seed_if_empty(db: Session) -> None:
    """Populate initial pharmacy racks, refrigerator, and medicines if DB is empty."""
    if db.query(StorageUnit).count() > 0:
        return

    rack_spec = StorageUnitFactory.create_unit(StorageUnitType.RACK)
    fridge_spec = StorageUnitFactory.create_unit(StorageUnitType.REFRIGERATOR)

    rack_a = StorageUnit(
        name="Rack A (General)",
        unit_type=rack_spec.unit_type.value,
        temperature_range=rack_spec.temperature_range,
        slots=[Slot(slot_code="A1"), Slot(slot_code="A2"), Slot(slot_code="A3")],
    )
    rack_b = StorageUnit(
        name="Rack B (Syrups & Ointments)",
        unit_type=rack_spec.unit_type.value,
        temperature_range=rack_spec.temperature_range,
        slots=[Slot(slot_code="B1"), Slot(slot_code="B2")],
    )
    fridge_1 = StorageUnit(
        name="Fridge 1 (Cold Chain)",
        unit_type=fridge_spec.unit_type.value,
        temperature_range=fridge_spec.temperature_range,
        slots=[Slot(slot_code="F1"), Slot(slot_code="F2"), Slot(slot_code="F3")],
    )

    db.add_all([rack_a, rack_b, fridge_1])
    db.flush()

    sample_medicines = [
        Medicine(
            name="Paracetamol 500mg",
            medicine_type="Tablet",
            requires_refrigeration=False,
            unit_price=2.50,
            quantity=120,
            low_stock_threshold=20,
            slot_id=rack_a.slots[0].id,
        ),
        Medicine(
            name="Amoxicillin 250mg",
            medicine_type="Capsule",
            requires_refrigeration=False,
            unit_price=8.00,
            quantity=65,
            low_stock_threshold=15,
            slot_id=rack_a.slots[1].id,
        ),
        Medicine(
            name="Cough Relief Syrup",
            medicine_type="Syrup",
            requires_refrigeration=False,
            unit_price=12.00,
            quantity=30,
            low_stock_threshold=10,
            slot_id=rack_b.slots[0].id,
        ),
        Medicine(
            name="Insulin Glargine",
            medicine_type="Insulin",
            requires_refrigeration=True,
            unit_price=45.00,
            quantity=18,
            low_stock_threshold=8,
            slot_id=fridge_1.slots[0].id,
        ),
        Medicine(
            name="Tetanus Toxoid Vaccine",
            medicine_type="Injection",
            requires_refrigeration=True,
            unit_price=28.50,
            quantity=12,
            low_stock_threshold=5,
            slot_id=fridge_1.slots[1].id,
        ),
    ]
    db.add_all(sample_medicines)
    db.commit()

