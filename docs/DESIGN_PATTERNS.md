# 2. Design Patterns & UML Class Diagram

The backend implements **four** Gang-of-Four design patterns spanning all **three** categories (Creational, Structural, Behavioral). Each pattern is highlighted with `# DESIGN PATTERN:` comments in the source code.

## 2.1 Pattern Summary

### 1. Factory Method (Creational) — `backend/app/patterns/storage_factory.py`
- **Problem Solved**: Encapsulates creation of `RackSpec` (`15°C - 25°C`) and `RefrigeratorSpec` (`2°C - 8°C`) along with their `can_store(requires_refrigeration)` validation logic, eliminating scattered `if/else` checks across services.
- **Alternative Rejected**: *Simple hardcoded `if unit_type == "REFRIGERATOR"` dictionaries in `PharmacyService`*. Rejected because adding a new storage type (e.g., `FREEZER` at `-20°C`) would require editing every service method instead of registering a new `StorageUnitSpec` subclass.

### 2. Decorator (Structural) — `backend/app/patterns/billing_decorator.py`
- **Problem Solved**: Dynamically composes billing calculations (`BaseBillCalculator` -> `DiscountDecorator` -> `TaxDecorator`) at runtime without modifying the base calculator or creating combinatorial subclasses.
- **Alternative Rejected**: *Monolithic `calculate_bill(subtotal, discount, tax)` function or inheritance subclasses (`DiscountedTaxedBill`)*. Rejected because inheritance causes class explosion when new modifiers (e.g., insurance copay, senior discount) are introduced.

### 3. Strategy (Behavioral) — `backend/app/patterns/summary_strategy.py`
- **Problem Solved**: Encapsulates `day`, `week`, and `month` date-window calculations into interchangeable `SalesSummaryStrategy` implementations (`DailySummaryStrategy`, `WeeklySummaryStrategy`, `MonthlySummaryStrategy`) resolved by `SalesSummaryContext`.
- **Alternative Rejected**: *`if/elif/else` branching inside `PharmacyService.get_sales_summary()`*. Rejected because it violates the Open/Closed Principle when adding new reporting windows (e.g., `quarter`, `year`).

### 4. Observer (Behavioral) — `backend/app/patterns/stock_observer.py`
- **Problem Solved**: Decouples stock deduction during a sale from downstream reactions (`LowStockAlertObserver` generating restock warnings when `remaining_qty <= threshold`).
- **Alternative Rejected**: *Direct coupling of alert/notification formatting inside `PharmacyService.process_sale()`*. Rejected because future observers (e.g., email/SMS restock notifier, audit logger) should attach without modifying billing logic.

## 2.2 UML Class Diagram

```mermaid
classDiagram
    class StorageUnitSpec {
        <<abstract>>
        +unit_type() StorageUnitType
        +temperature_range() str
        +can_store(requires_refrigeration: bool) bool
    }
    class RackSpec {
        +can_store(requires_refrigeration: bool) bool
    }
    class RefrigeratorSpec {
        +can_store(requires_refrigeration: bool) bool
    }
    class StorageUnitFactory {
        +create_unit(unit_type: StorageUnitType) StorageUnitSpec
    }
    StorageUnitSpec <|-- RackSpec
    StorageUnitSpec <|-- RefrigeratorSpec
    StorageUnitFactory ..> StorageUnitSpec : creates

    class BillCalculator {
        <<abstract>>
        +calculate() BillBreakdown
    }
    class BaseBillCalculator {
        -subtotal: float
        +calculate() BillBreakdown
    }
    class BillDecorator {
        -wrapped: BillCalculator
        +calculate() BillBreakdown
    }
    class DiscountDecorator {
        -discount_percent: float
        +calculate() BillBreakdown
    }
    class TaxDecorator {
        -tax_percent: float
        +calculate() BillBreakdown
    }
    BillCalculator <|-- BaseBillCalculator
    BillCalculator <|-- BillDecorator
    BillDecorator o-- BillCalculator
    BillDecorator <|-- DiscountDecorator
    BillDecorator <|-- TaxDecorator

    class SalesSummaryStrategy {
        <<abstract>>
        +get_start_datetime() datetime
        +period() SummaryPeriod
    }
    class DailySummaryStrategy
    class WeeklySummaryStrategy
    class MonthlySummaryStrategy
    class SalesSummaryContext {
        +get_strategy(period: SummaryPeriod) SalesSummaryStrategy
    }
    SalesSummaryStrategy <|-- DailySummaryStrategy
    SalesSummaryStrategy <|-- WeeklySummaryStrategy
    SalesSummaryStrategy <|-- MonthlySummaryStrategy
    SalesSummaryContext --> SalesSummaryStrategy

    class StockObserver {
        <<abstract>>
        +on_stock_updated(name, qty, threshold) str
    }
    class LowStockAlertObserver
    class StockSubject {
        -observers: List~StockObserver~
        +attach(observer)
        +notify(name, qty, threshold) List~str~
    }
    StockObserver <|-- LowStockAlertObserver
    StockSubject o-- StockObserver

    class PharmacyService {
        -repo: PharmacyRepository
        -stock_subject: StockSubject
        +create_storage_unit()
        +add_medicine()
        +process_sale()
        +get_sales_summary()
    }
    PharmacyService --> StorageUnitFactory
    PharmacyService --> BillCalculator
    PharmacyService --> SalesSummaryContext
    PharmacyService --> StockSubject
```

