"""Unit tests for the four Design Patterns (Factory, Decorator, Strategy, Observer)."""

from datetime import datetime, timezone
import pytest

from app.models.schemas import StorageUnitType, SummaryPeriod
from app.patterns.billing_decorator import (
    BaseBillCalculator,
    DiscountDecorator,
    TaxDecorator,
)
from app.patterns.stock_observer import LowStockAlertObserver, StockSubject
from app.patterns.storage_factory import RackSpec, RefrigeratorSpec, StorageUnitFactory
from app.patterns.summary_strategy import (
    DailySummaryStrategy,
    MonthlySummaryStrategy,
    SalesSummaryContext,
    WeeklySummaryStrategy,
)


def test_storage_factory_creates_rack_and_refrigerator():
    rack = StorageUnitFactory.create_unit(StorageUnitType.RACK)
    fridge = StorageUnitFactory.create_unit(StorageUnitType.REFRIGERATOR)

    assert isinstance(rack, RackSpec)
    assert rack.can_store(requires_refrigeration=False) is True
    assert rack.can_store(requires_refrigeration=True) is False
    assert "Room Temp" in rack.temperature_range

    assert isinstance(fridge, RefrigeratorSpec)
    assert fridge.can_store(requires_refrigeration=True) is True
    assert "2°C - 8°C" in fridge.temperature_range


def test_billing_decorator_applies_discount_and_tax():
    base = BaseBillCalculator(100.0)
    discounted = DiscountDecorator(base, discount_percent=10.0)
    taxed = TaxDecorator(discounted, tax_percent=5.0)
    result = taxed.calculate()

    assert result.subtotal == 100.0
    assert result.discount_amount == 10.0
    assert result.tax_amount == 4.5
    assert result.total_amount == 94.5


def test_billing_decorator_rejects_invalid_values():
    with pytest.raises(ValueError):
        BaseBillCalculator(-5.0)
    with pytest.raises(ValueError):
        DiscountDecorator(BaseBillCalculator(50.0), 150.0)
    with pytest.raises(ValueError):
        TaxDecorator(BaseBillCalculator(50.0), -1.0)


def test_summary_strategy_context_resolves_periods():
    ref = datetime(2026, 11, 30, 15, 30, 0, tzinfo=timezone.utc)

    day_strategy = SalesSummaryContext.get_strategy(SummaryPeriod.DAY)
    week_strategy = SalesSummaryContext.get_strategy(SummaryPeriod.WEEK)
    month_strategy = SalesSummaryContext.get_strategy(SummaryPeriod.MONTH)

    assert isinstance(day_strategy, DailySummaryStrategy)
    assert day_strategy.get_start_datetime(ref) == datetime(2026, 11, 30, 0, 0, 0, tzinfo=timezone.utc)

    assert isinstance(week_strategy, WeeklySummaryStrategy)
    assert (ref - week_strategy.get_start_datetime(ref)).days == 7

    assert isinstance(month_strategy, MonthlySummaryStrategy)
    assert (ref - month_strategy.get_start_datetime(ref)).days == 30


def test_stock_observer_emits_alert_only_at_or_below_threshold():
    subject = StockSubject()
    observer = LowStockAlertObserver()
    subject.attach(observer)

    assert subject.notify("Paracetamol", remaining_qty=25, threshold=10) == []

    alerts = subject.notify("Insulin", remaining_qty=5, threshold=8)
    assert len(alerts) == 1
    assert "LOW STOCK ALERT" in alerts[0]
    assert "Insulin" in alerts[0]

    subject.detach(observer)
    assert subject.notify("Insulin", remaining_qty=2, threshold=8) == []

