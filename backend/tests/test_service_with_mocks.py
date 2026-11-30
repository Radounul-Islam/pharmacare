"""Unit tests for PharmacyService using unittest.mock to isolate the ORM repository."""

from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.models.schemas import (
    MedicineCreate,
    MedicineType,
    SaleItemRequest,
    SaleRequest,
    SummaryPeriod,
)
from app.services.pharmacy_service import DomainValidationError, PharmacyService


def _make_mock_medicine(
    med_id: int = 1,
    name: str = "Insulin",
    price: float = 50.0,
    qty: int = 12,
    threshold: int = 10,
    unit_type: str = "REFRIGERATOR",
):
    unit = SimpleNamespace(name="Fridge 1", unit_type=unit_type)
    slot = SimpleNamespace(id=10, slot_code="F1", storage_unit=unit)
    return SimpleNamespace(
        id=med_id,
        name=name,
        medicine_type="Insulin",
        requires_refrigeration=(unit_type == "REFRIGERATOR"),
        unit_price=price,
        quantity=qty,
        low_stock_threshold=threshold,
        slot_id=10,
        slot=slot,
    )


def test_add_cold_medicine_to_rack_raises_domain_error():
    mock_repo = MagicMock()
    mock_repo.get_slot_with_unit.return_value = SimpleNamespace(
        id=1,
        slot_code="A1",
        storage_unit=SimpleNamespace(name="Rack A", unit_type="RACK"),
    )
    service = PharmacyService(mock_repo)

    payload = MedicineCreate(
        name="Insulin Glargine",
        medicine_type=MedicineType.INSULIN,
        requires_refrigeration=True,
        unit_price=45.0,
        quantity=10,
        low_stock_threshold=5,
        slot_id=1,
    )

    with pytest.raises(DomainValidationError, match="requires refrigeration"):
        service.add_medicine(payload)

    mock_repo.create_medicine.assert_not_called()


def test_process_sale_deducts_stock_calculates_bill_and_triggers_alert():
    mock_repo = MagicMock()
    med = _make_mock_medicine(med_id=1, name="Insulin", price=40.0, qty=12, threshold=10)
    mock_repo.get_medicine.return_value = med

    now = datetime.now(timezone.utc)
    mock_repo.create_bill.return_value = SimpleNamespace(
        id=99,
        bill_number="BILL-20261130-ABC123",
        subtotal=120.0,
        discount_amount=12.0,
        tax_amount=5.4,
        total_amount=113.4,
        created_at=now,
        items=[
            SimpleNamespace(
                medicine_id=1,
                medicine_name="Insulin",
                quantity=3,
                unit_price=40.0,
                line_total=120.0,
            )
        ],
    )

    service = PharmacyService(mock_repo)
    bill = service.process_sale(
        SaleRequest(
            items=[SaleItemRequest(medicine_id=1, quantity=3)],
            discount_percent=10.0,
            tax_percent=5.0,
        )
    )

    # Stock dropped from 12 to 9 (below threshold 10)
    mock_repo.update_medicine_stock.assert_called_once_with(med, 9)
    mock_repo.create_bill.assert_called_once()
    assert bill.total_amount == 113.4
    assert len(bill.low_stock_alerts) == 1
    assert "LOW STOCK ALERT" in bill.low_stock_alerts[0]


def test_process_sale_rejects_insufficient_stock():
    mock_repo = MagicMock()
    med = _make_mock_medicine(med_id=1, name="Paracetamol", qty=2, unit_type="RACK")
    mock_repo.get_medicine.return_value = med

    service = PharmacyService(mock_repo)
    with pytest.raises(DomainValidationError, match="Insufficient stock"):
        service.process_sale(SaleRequest(items=[SaleItemRequest(medicine_id=1, quantity=5)]))

    mock_repo.update_medicine_stock.assert_not_called()
    mock_repo.create_bill.assert_not_called()


def test_get_sales_summary_aggregates_mocked_repo_data():
    mock_repo = MagicMock()
    mock_repo.get_sales_aggregation.return_value = (
        250.0,
        2,
        [
            {
                "medicine_id": 1,
                "medicine_name": "Paracetamol 500mg",
                "medicine_type": "Tablet",
                "total_quantity_sold": 40,
                "total_revenue": 100.0,
                "current_stock": 10,
                "needs_restock": True,
            }
        ],
    )
    service = PharmacyService(mock_repo)
    summary = service.get_sales_summary(SummaryPeriod.WEEK)

    assert summary.period == SummaryPeriod.WEEK
    assert summary.total_revenue == 250.0
    assert summary.total_units_sold == 40
    assert summary.total_bills == 2
    assert summary.top_medicines[0].needs_restock is True

