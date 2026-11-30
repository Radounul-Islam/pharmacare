"""SQLAlchemy ORM models for Pharmacy Inventory Management."""

from datetime import datetime, timezone
from typing import List

from sqlalchemy import Boolean, CheckConstraint, DateTime, Float, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class StorageUnit(Base):
    """Represents a pharmacy Rack or Refrigerator."""

    __tablename__ = "storage_units"
    __table_args__ = (
        CheckConstraint("unit_type IN ('RACK', 'REFRIGERATOR')", name="ck_unit_type"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(60), unique=True, nullable=False)
    unit_type: Mapped[str] = mapped_column(String(20), nullable=False)
    temperature_range: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    slots: Mapped[List["Slot"]] = relationship(
        "Slot", back_populates="storage_unit", cascade="all, delete-orphan"
    )


class Slot(Base):
    """Represents an individual slot inside a Rack or Refrigerator."""

    __tablename__ = "slots"
    __table_args__ = (
        UniqueConstraint("storage_unit_id", "slot_code", name="uq_unit_slot"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    storage_unit_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("storage_units.id", ondelete="CASCADE"), nullable=False
    )
    slot_code: Mapped[str] = mapped_column(String(30), nullable=False)

    storage_unit: Mapped["StorageUnit"] = relationship("StorageUnit", back_populates="slots")
    medicines: Mapped[List["Medicine"]] = relationship("Medicine", back_populates="slot")


class Medicine(Base):
    """Represents a medicine batch stored in a specific slot."""

    __tablename__ = "medicines"
    __table_args__ = (
        CheckConstraint("unit_price > 0", name="ck_medicine_price"),
        CheckConstraint("quantity >= 0", name="ck_medicine_qty"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    medicine_type: Mapped[str] = mapped_column(String(40), nullable=False)
    requires_refrigeration: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    unit_price: Mapped[float] = mapped_column(Float, nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    low_stock_threshold: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    slot_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("slots.id", ondelete="RESTRICT"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    slot: Mapped["Slot"] = relationship("Slot", back_populates="medicines")
    bill_items: Mapped[List["BillItem"]] = relationship("BillItem", back_populates="medicine")


class Bill(Base):
    """Represents a customer sale invoice/bill."""

    __tablename__ = "bills"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    bill_number: Mapped[str] = mapped_column(String(40), unique=True, nullable=False)
    subtotal: Mapped[float] = mapped_column(Float, nullable=False)
    discount_amount: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    tax_amount: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    total_amount: Mapped[float] = mapped_column(Float, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)

    items: Mapped[List["BillItem"]] = relationship(
        "BillItem", back_populates="bill", cascade="all, delete-orphan"
    )


class BillItem(Base):
    """Represents a single medicine line item on a bill."""

    __tablename__ = "bill_items"
    __table_args__ = (
        CheckConstraint("quantity > 0", name="ck_bill_item_qty"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    bill_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("bills.id", ondelete="CASCADE"), nullable=False
    )
    medicine_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("medicines.id"), nullable=False
    )
    medicine_name: Mapped[str] = mapped_column(String(100), nullable=False)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[float] = mapped_column(Float, nullable=False)
    line_total: Mapped[float] = mapped_column(Float, nullable=False)

    bill: Mapped["Bill"] = relationship("Bill", back_populates="items")
    medicine: Mapped["Medicine"] = relationship("Medicine", back_populates="bill_items")

