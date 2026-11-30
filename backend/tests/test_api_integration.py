"""Integration tests for FastAPI endpoints with an in-memory SQLite ORM database."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app


@pytest.fixture()
def client():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    @event.listens_for(engine, "connect")
    def _set_pragma(dbapi_conn, _rec):
        cur = dbapi_conn.cursor()
        cur.execute("PRAGMA foreign_keys=ON")
        cur.close()

    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_end_to_end_rack_fridge_sale_billing_and_analytics(client: TestClient):
    # 1. Create Rack and Refrigerator with slots
    rack_res = client.post(
        "/api/storage-units",
        json={"name": "Rack A", "unit_type": "RACK", "slot_codes": ["A1", "A2"]},
    )
    assert rack_res.status_code == 201
    rack_slot_id = rack_res.json()["slots"][0]["id"]

    fridge_res = client.post(
        "/api/storage-units",
        json={"name": "Fridge 1", "unit_type": "REFRIGERATOR", "slot_codes": ["F1"]},
    )
    assert fridge_res.status_code == 201
    fridge_slot_id = fridge_res.json()["slots"][0]["id"]

    # 2. Reject cold-chain medicine in Rack
    bad_med = client.post(
        "/api/medicines",
        json={
            "name": "Insulin",
            "medicine_type": "Insulin",
            "requires_refrigeration": True,
            "unit_price": 40.0,
            "quantity": 10,
            "low_stock_threshold": 5,
            "slot_id": rack_slot_id,
        },
    )
    assert bad_med.status_code == 400

    # 3. Add cold-chain medicine to Fridge & room-temp medicine to Rack
    med1 = client.post(
        "/api/medicines",
        json={
            "name": "Paracetamol",
            "medicine_type": "Tablet",
            "requires_refrigeration": False,
            "unit_price": 5.0,
            "quantity": 50,
            "low_stock_threshold": 10,
            "slot_id": rack_slot_id,
        },
    ).json()
    med2 = client.post(
        "/api/medicines",
        json={
            "name": "Insulin",
            "medicine_type": "Insulin",
            "requires_refrigeration": True,
            "unit_price": 40.0,
            "quantity": 8,
            "low_stock_threshold": 5,
            "slot_id": fridge_slot_id,
        },
    ).json()

    # 4. Sell medicines and generate bill
    sale_res = client.post(
        "/api/sales",
        json={
            "items": [
                {"medicine_id": med1["id"], "quantity": 10},
                {"medicine_id": med2["id"], "quantity": 4},
            ],
            "discount_percent": 0.0,
            "tax_percent": 5.0,
        },
    )
    assert sale_res.status_code == 201
    bill = sale_res.json()
    assert bill["subtotal"] == 210.0  # 10*5 + 4*40
    assert bill["tax_amount"] == 10.5
    assert bill["total_amount"] == 220.5
    assert len(bill["low_stock_alerts"]) == 1  # Insulin dropped to 4 <= 5

    # 5. Verify stock decreased
    meds = client.get("/api/medicines").json()
    qty_map = {m["name"]: m["quantity"] for m in meds}
    assert qty_map["Paracetamol"] == 40
    assert qty_map["Insulin"] == 4

    # 6. Verify daily sales & period summaries (day, week, month)
    daily = client.get("/api/analytics/daily").json()
    assert daily["total_units_sold"] == 14
    assert daily["total_bills"] == 1

    for period in ("day", "week", "month"):
        summary = client.get(f"/api/analytics/summary?period={period}").json()
        assert summary["period"] == period
        assert summary["top_medicines"][0]["medicine_name"] == "Paracetamol"


def test_update_and_delete_medicine_slot_and_unit(client: TestClient):
    rack = client.post(
        "/api/storage-units",
        json={"name": "Rack Z", "unit_type": "RACK", "slot_codes": ["Z1"]},
    ).json()
    slot_z1 = rack["slots"][0]["id"]

    # Add slot Z2
    slot_z2 = client.post(
        f"/api/storage-units/{rack['id']}/slots", json={"slot_code": "Z2"}
    ).json()
    assert slot_z2["slot_code"] == "Z2"

    # Create medicine in Z1
    med = client.post(
        "/api/medicines",
        json={
            "name": "Ibuprofen",
            "medicine_type": "Tablet",
            "requires_refrigeration": False,
            "unit_price": 4.0,
            "quantity": 30,
            "low_stock_threshold": 5,
            "slot_id": slot_z1,
        },
    ).json()

    # Update medicine (price, qty, and move to Z2)
    updated = client.put(
        f"/api/medicines/{med['id']}",
        json={"unit_price": 6.5, "quantity": 45, "slot_id": slot_z2["id"]},
    )
    assert updated.status_code == 200
    assert updated.json()["unit_price"] == 6.5
    assert updated.json()["quantity"] == 45
    assert updated.json()["slot_code"] == "Z2"

    # Cannot delete non-empty slot Z2
    assert client.delete(f"/api/slots/{slot_z2['id']}").status_code == 400

    # Delete medicine, then delete slots, then delete rack
    assert client.delete(f"/api/medicines/{med['id']}").status_code == 204
    assert client.delete(f"/api/slots/{slot_z1}").status_code == 204
    assert client.delete(f"/api/slots/{slot_z2['id']}").status_code == 204
    assert client.delete(f"/api/storage-units/{rack['id']}").status_code == 204

