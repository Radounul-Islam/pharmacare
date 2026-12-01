# PharmaCare — Software Engineering Project Report

**Project**: Pharmacy Shop Inventory, Cold-Chain Storage, Billing & Sales Analytics System  
**Tech Stack**: Python 3.12 · FastAPI · SQLAlchemy 2.0 ORM · SQLite · React 19 · Vite 6 · TailwindCSS v4 · PyTest  
**Repository**: [https://github.com/Radounul-Islam/pharmacare.git](https://github.com/Radounul-Islam/pharmacare.git)

---

## 1. Requirements & Prototype

### 1.1 Functional Requirements

| ID | Requirement | Description |
|----|-------------|-------------|
| **FR-1** | **Storage Unit Management** | Create and remove Racks (`15°C – 25°C`) and Refrigerators (`2°C – 8°C`), and add/remove labeled slots (e.g., `A1`, `F1`). |
| **FR-2** | **Medicine Placement** | Add medicines with name, type (`Tablet`, `Capsule`, `Syrup`, `Injection`, `Insulin`, `Ointment`, `Drops`), unit price, quantity, low-stock threshold, and refrigeration flag into a specific slot. |
| **FR-3** | **Cold-Chain Validation** | Reject placing any medicine with `requires_refrigeration = true` into a Room-Temperature Rack slot. |
| **FR-4** | **Medicine Update & Restock** | Edit medicine details (name, type, price, quantity, threshold, slot) and perform quick restocks without creating duplicate entries. |
| **FR-5** | **Fast POS Search & Billing** | Search thousands of medicines by name, type, rack/fridge, or slot; add items to a cart; deduct stock counts on sale; apply discount/tax; and generate an itemized bill. |
| **FR-6** | **Low-Stock Alerts** | Automatically emit a `LOW STOCK ALERT` when a sale drops a medicine's count at or below its `low_stock_threshold`. |
| **FR-7** | **Daily Sales Tracking** | Track daily total revenue, total units sold, total bills, and individual medicine sold counts and revenue. |
| **FR-8** | **Top-Sold Summary (Day/Week/Month)** | Rank the most sold medicines over `day`, `week`, or `month` windows and flag high-demand / low-stock items for replenishment. |

### 1.2 Non-Functional Requirements

- **Data Integrity**: Enforced via SQLAlchemy ORM foreign keys (`PRAGMA foreign_keys=ON`), `UNIQUE` constraints on storage unit names and `(storage_unit_id, slot_code)`, and `CHECK` constraints (`unit_price > 0`, `quantity >= 0`).
- **Maintainability**: Layered architecture (`Router -> Service -> Repository -> ORM`) with four Gang-of-Four design patterns and 90% PyTest code coverage.
- **Usability & Scalability**: Responsive TailwindCSS v4 UI; POS search caps rendered results at 50 matches with instant filtering and `Enter` quick-add to stay responsive with thousands of medicines.

### 1.3 User Stories

- **US-1 (Pharmacist)**: *As a pharmacist, I want to organize racks and refrigerators into slots so every medicine has a physical location.*
- **US-2 (Pharmacist)**: *As a pharmacist, I want the system to block placing cold-chain medicines on room-temperature racks so temperature-sensitive stock is protected.*
- **US-3 (Cashier)**: *As a cashier, I want to search medicines quickly, generate an itemized bill, and automatically decrease slot stock counts.*
- **US-4 (Shop Owner)**: *As a shop owner, I want daily sales totals and day/week/month top-sold rankings so I know which medicines to restock.*

### 1.4 UI Prototype / Mockup

```text
+-----------------------------------------------------------------------+
| [Pill] PharmaCare         [Inventory & Slots] [Sell & Billing] [Stats]|
+-----------------------------------------------------------------------+
| + Add Medicine to Slot             | + Add Rack or Refrigerator       |
| Name: [Insulin        ] [Insulin]  | Name: [Fridge 2     ] [FRIDGE]   |
| Price:[45.00] Qty:[18]             | Slots:[F4, F5                 ]  |
| Slot: [[FRIDGE] Fridge 1 -> F1]    |              [Create Unit]       |
| [x] Requires Refrigeration  [Save] |                                  |
+-----------------------------------------------------------------------+
| Racks & Refrigerators                                                 |
| +---------------------------+  +------------------------------------+ |
| | Rack A (15-25°C) [RACK]   |  | Fridge 1 (2-8°C) [REFRIGERATOR]    | |
| | Slot A1:                  |  | Slot F1:                           | |
| |  Paracetamol  120 pcs     |  |  Insulin Glargine  18 pcs          | |
| +---------------------------+  +------------------------------------+ |
+-----------------------------------------------------------------------+
```

---

## 2. Process Model: Agile (Iterative Sprints)

We adopted the **Agile** process model, delivering PharmaCare in short vertical sprints on isolated feature branches:

1. **Sprint 1 (`feat/database-and-models`)**: Designed SQLite schema and revised it from raw `sqlite3` to **SQLAlchemy 2.0 ORM** after PR review.
2. **Sprint 2 (`feat/design-patterns-and-services`)**: Implemented Factory Method, Decorator, Strategy, and Observer patterns with `PharmacyService`.
3. **Sprint 3 (`feat/fastapi-endpoints` & `feat/pytest-tdd-suite`)**: Built REST endpoints and TDD PyTest suite with `MagicMock` isolation.
4. **Sprint 4 (`feat/react-tailwind-ui`)**: Built the React 19 + TailwindCSS v4 dashboard.
5. **Sprint 5 (`feat/inventory-crud-actions` & `feat/pos-medicine-search`)**: Iterated on client usability feedback—adding full Update/Delete CRUD and fast POS search for large inventories.

**Justification**: Agile allowed us to incorporate architectural feedback (switching to SQLAlchemy ORM) and usability improvements (adding medicine search and edit/delete controls) mid-project without disrupting completed modules.

---

## 3. Design Patterns & UML Class Diagram

Four Gang-of-Four patterns spanning all three categories are implemented in `backend/app/patterns/` and marked with `# DESIGN PATTERN:` comments:

| Pattern | Category | File | Problem Solved | Alternative Rejected |
|---------|----------|------|----------------|----------------------|
| **Factory Method** | Creational | `storage_factory.py` | Centralizes `RackSpec` (`15°C–25°C`) and `RefrigeratorSpec` (`2°C–8°C`) creation and `can_store()` cold-chain rules. | Hardcoded `if/else` dictionaries in `PharmacyService` (harder to extend for new unit types like `-20°C` Freezers). |
| **Decorator** | Structural | `billing_decorator.py` | Dynamically composes `BaseBillCalculator` -> `DiscountDecorator` -> `TaxDecorator` at runtime. | Inheritance subclasses (`DiscountedTaxedBill`), which cause class explosion as modifiers grow. |
| **Strategy** | Behavioral | `summary_strategy.py` | Encapsulates `day`, `week`, and `month` date-window logic into `SalesSummaryStrategy` classes. | `if/elif/else` branching inside `get_sales_summary()`, violating Open/Closed Principle. |
| **Observer** | Behavioral | `stock_observer.py` | Decouples stock deduction from `LowStockAlertObserver` notifications when stock hits threshold. | Formatting alert strings directly inside `process_sale()`, tightly coupling billing to notifications. |

```mermaid
classDiagram
    class StorageUnitSpec {
        <<abstract>>
        +unit_type() StorageUnitType
        +temperature_range() str
        +can_store(requires_refrigeration: bool) bool
    }
    class RackSpec
    class RefrigeratorSpec
    class StorageUnitFactory {
        +create_unit(unit_type) StorageUnitSpec
    }
    StorageUnitSpec <|-- RackSpec
    StorageUnitSpec <|-- RefrigeratorSpec
    StorageUnitFactory ..> StorageUnitSpec : creates

    class BillCalculator {
        <<abstract>>
        +calculate() BillBreakdown
    }
    class BaseBillCalculator
    class BillDecorator
    class DiscountDecorator
    class TaxDecorator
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
        +get_strategy(period) SalesSummaryStrategy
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

---

## 4. Software Testing Report (PyTest + Mocks)

### 4.1 Test Strategy
- **Pattern Unit Tests** (`backend/tests/test_patterns.py`): 5 tests covering Factory Method, Decorator, Strategy, and Observer behaviors and invalid-input errors.
- **Mocked Service Unit Tests** (`backend/tests/test_service_with_mocks.py`): 4 tests using `unittest.mock.MagicMock` to isolate `PharmacyRepository` (no database touched), verifying cold-chain rejection, stock deduction, billing math, low-stock alerts, and insufficient-stock guards.
- **API Integration Tests** (`backend/tests/test_api_integration.py`): 2 end-to-end FastAPI `TestClient` tests using an in-memory SQLite ORM database (`sqlite:///:memory:` with `StaticPool`), verifying Rack/Fridge creation, cold-chain rejection, sales/billing, daily & day/week/month summaries, and update/delete CRUD.

### 4.2 Observed Test & Coverage Output

Command:
```bash
cd backend && .venv/bin/pytest -v --cov=app --cov-report=term-missing
```

```text
11 passed, 1 warning in 3.08s
TOTAL Statements: 686 | Missed: 70 | Coverage: 90%
- app/models/orm_models.py: 100%
- app/models/schemas.py: 100%
- app/patterns/billing_decorator.py: 100%
- app/patterns/stock_observer.py: 100%
- app/patterns/storage_factory.py: 97%
- app/patterns/summary_strategy.py: 97%
- app/repositories/pharmacy_repo.py: 94%
```

*(Run the command above in your terminal to capture the PyTest coverage screenshot for submission.)*

---

## 5. Configuration Management & Git Screenshots

### 5.1 Branching & PR Review Log

- **Branch Naming**: `feat/<feature-name>` and `docs/<topic>` merged into `main` via `--no-ff`.
- **PR #1 (`feat/database-and-models`) — Revised**: Initial raw `sqlite3` implementation was revised to **SQLAlchemy 2.0 ORM** after review (`feat(orm): add SQLAlchemy ORM models and Pydantic schemas`).
- **PR #2–#6 (`feat/design-patterns-and-services`, `feat/fastapi-endpoints`, `feat/pytest-tdd-suite`, `feat/react-tailwind-ui`, `feat/inventory-crud-actions`, `feat/pos-medicine-search`) — Accepted**.

### 5.2 Merge Conflict Resolution

Two concurrent branches modified `backend/app/config.py`:
- `feat/config-tax-default` set `DEFAULT_TAX_PERCENT = 7.5`.
- `feat/config-low-stock-threshold` set `DEFAULT_LOW_STOCK_THRESHOLD = 15` and `CURRENCY_SYMBOL = "USD $"`.

Merging `feat/config-low-stock-threshold` after `feat/config-tax-default` triggered `CONFLICT (content): Merge conflict in backend/app/config.py`. We resolved it in commit `13a2e95` by retaining both `DEFAULT_TAX_PERCENT = 7.5` and `DEFAULT_LOW_STOCK_THRESHOLD = 15` while standardizing `CURRENCY_SYMBOL = "$"`.

### 5.3 Terminal Commands for Git Screenshots

Execute these commands in the project root and take screenshots of the terminal output:

```bash
# 1. Full commit graph showing feature branches, merges, and conflict resolution
git log --graph --oneline --all -n 25

# 2. All local and remote-tracking branches
git branch -a

# 3. Merge conflict resolution commit details
git show 13a2e95 --stat
```

---

## 6. Learning Log & Reflection Essay

### 6.1 Learning Log (PyTest — Self-Directed Tool)

| Session | Focus | Outcome |
|---------|-------|---------|
| 1 | PyTest basics & `pytest.raises` | Replaced verbose `unittest.TestCase` boilerplate with concise assertions for design patterns. |
| 2 | `unittest.mock.MagicMock` | Isolated `PharmacyService` from SQLite ORM to test business rules deterministically. |
| 3 | Fixtures & FastAPI `TestClient` | Built `@pytest.fixture` with `StaticPool` in-memory SQLite and `app.dependency_overrides[get_db]`. |
| 4 | Coverage Analysis (`pytest-cov`) | Used `--cov-report=term-missing` to reach 90%+ coverage across models, patterns, and repositories. |

### 6.2 Reflection Essay

Building PharmaCare required translating everyday pharmacy operations—rack and refrigerator slot organization, cold-chain safety, point-of-sale billing, and sales analytics—into a maintainable full-stack architecture. One of my most important technical decisions was refactoring the persistence layer from raw `sqlite3` SQL queries to **SQLAlchemy 2.0 ORM**. Although raw SQL initially felt faster to prototype, introducing relationships between `StorageUnit`, `Slot`, `Medicine`, `Bill`, and `BillItem` made ORM models far cleaner and safer. Combined with Pydantic schemas and a dedicated `PharmacyRepository`, this separation allowed the service layer to remain completely decoupled from database internals. Another key architectural decision was applying four Gang-of-Four design patterns—Factory Method, Decorator, Strategy, and Observer—to real domain problems rather than forcing them synthetically. For instance, `StorageUnitFactory` naturally encapsulated temperature constraints and cold-chain validation, while `DiscountDecorator` and `TaxDecorator` kept billing calculations composable and easy to unit-test.

Several practical challenges tested my debugging and design skills during development. First, when migrating to an in-memory SQLite database for FastAPI integration tests, SQLite's default connection behavior caused tables to disappear across sessions until I configured SQLAlchemy's `StaticPool` and `check_same_thread=False`. Second, running the Vite development server alongside FastAPI surfaced local port conflicts (`8000` and `5173` already occupied) and proxy `EPERM` errors inside a restricted shell environment; diagnosing the Vite proxy logs taught me to parameterize `VITE_API_TARGET` via environment variables and verify API reachability directly. Third, evaluating the billing interface from a real pharmacist's perspective revealed that scrolling through a flat list fails when a shop stocks thousands of medicines. Adding instant client-side filtering, type selection, `Enter`-key quick-add, and a 50-item render cap solved this scalability bottleneck without complicating the user experience. Finally, intentionally triggering and resolving a Git merge conflict in `config.py` reinforced how important small, focused commits are when multiple branches touch shared configuration.

For self-directed learning, I chose **PyTest** (`pytest` and `pytest-cov`) and evaluated it using the official PyTest documentation, FastAPI's testing guide, SQLAlchemy 2.0 ORM documentation, and TailwindCSS v4 release notes. The official PyTest and FastAPI guides were the most effective resources because their fixture and `dependency_overrides` patterns mapped directly onto our layered architecture. The `pytest-cov` terminal report (`--cov-report=term-missing`) was especially valuable, immediately highlighting untested error paths in our repository and service layers. In contrast, some third-party blog posts mixed older SQLAlchemy 1.x syntax with 2.0 patterns, which underscored the value of relying on primary documentation.

Looking ahead, the next skill I plan to learn is **CI/CD automation with GitHub Actions and Docker**. While our local PyTest suite and Vite production build run reliably on demand, configuring a GitHub Actions workflow to automatically execute `pytest --cov` and `npm run build` on every pull request—and packaging both services into reproducible Docker containers—will eliminate environment-specific issues and bring our Agile workflow closer to production-grade software engineering.
