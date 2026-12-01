# 3. Software Testing & Self-Directed Learning (PyTest)

## 3.1 Test-Driven Development (TDD) & Test Suite

The backend test suite in `backend/tests/` follows the Red-Green-Refactor TDD cycle:

1. **`tests/test_patterns.py`**: Unit tests verifying `StorageUnitFactory` (Rack vs Refrigerator cold-chain rules), `DiscountDecorator` + `TaxDecorator` calculations and validation errors, `SalesSummaryContext` period strategies, and `LowStockAlertObserver` attach/detach/threshold behavior.
2. **`tests/test_service_with_mocks.py`**: Isolated unit tests for `PharmacyService` using **`unittest.mock.MagicMock`** to mock `PharmacyRepository` (isolating the SQLite ORM database dependency). Verifies:
   - Cold-chain violation raises `DomainValidationError` and `repo.create_medicine` is never called.
   - Sale deducts stock, computes decorated bill total, and emits `LOW STOCK ALERT` via `StockSubject`.
   - Insufficient stock raises `DomainValidationError` without mutating DB.
   - Sales summary delegates to `SalesSummaryContext` and formats `needs_restock`.
3. **`tests/test_api_integration.py`**: End-to-end FastAPI `TestClient` integration tests using an in-memory SQLite ORM database (`sqlite:///:memory:` with `StaticPool`) via `app.dependency_overrides[get_db]`.

## 3.2 Coverage Summary

Command run:
```bash
cd backend && .venv/bin/pytest -v --cov=app --cov-report=term-missing
```

```text
Name                                Stmts   Miss  Cover   Missing
-----------------------------------------------------------------
app/__init__.py                         0      0   100%
app/database.py                        25      4    84%   46-50
app/main.py                            20      1    95%   44
app/models/__init__.py                  0      0   100%
app/models/orm_models.py               60      0   100%
app/models/schemas.py                  98      0   100%
app/patterns/__init__.py                0      0   100%
app/patterns/billing_decorator.py      45      0   100%
app/patterns/stock_observer.py         26      0   100%
app/patterns/storage_factory.py        37      1    97%   76
app/patterns/summary_strategy.py       34      1    97%   71
app/repositories/__init__.py            0      0   100%
app/repositories/pharmacy_repo.py      52      2    96%   35, 130
app/routers/__init__.py                 0      0   100%
app/routers/pharmacy_router.py         50     10    80%   35, 48-49, 81-84, 94-95, 100
app/seed.py                            17      1    94%   13
app/services/__init__.py                0      0   100%
app/services/pharmacy_service.py       91     12    87%   60-61, 67, 93-99, 110, 158
-----------------------------------------------------------------
TOTAL                                 555     32    94%
======================== 10 passed, 1 warning in 2.90s =========================
```

## 3.3 Self-Directed Learning Tool: PyTest

- **Why PyTest**: Selected over Python's built-in `unittest` for concise `assert` introspection, reusable `@pytest.fixture` dependency injection (e.g., spinning up isolated in-memory SQLite ORM sessions per test), `pytest.raises(..., match=...)` exception assertions, and `pytest-cov` line-by-line coverage reporting.
- **How It Was Applied**: Used fixtures for FastAPI `TestClient` + SQLAlchemy `StaticPool` in-memory DB, `unittest.mock.MagicMock` for repository isolation, and `--cov-report=term-missing` to identify and cover edge cases across all design patterns and services.

