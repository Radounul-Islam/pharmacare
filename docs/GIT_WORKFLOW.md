# 4. Configuration Management (Git Workflow)

## 4.1 Branching Convention

All features and tests were developed on dedicated branches using the `feat/<topic>` naming convention and merged into `main` with `--no-ff` merge commits:

- `feat/database-and-models` — SQLAlchemy ORM models (`StorageUnit`, `Slot`, `Medicine`, `Bill`, `BillItem`) and Pydantic schemas.
- `feat/design-patterns-and-services` — Factory Method, Decorator, Strategy, Observer patterns, `PharmacyRepository`, and `PharmacyService`.
- `feat/fastapi-endpoints` — FastAPI REST routers, seed data, and CORS configuration.
- `feat/pytest-tdd-suite` — PyTest unit, mocked service, and integration test suite.
- `feat/react-tailwind-ui` — React 19 + Vite + TailwindCSS v4 frontend.
- `feat/config-tax-default` & `feat/config-low-stock-threshold` — Concurrent configuration updates demonstrating merge conflict resolution.

## 4.2 Pull Request & Review Log

| PR # | Branch | Summary | Review Outcome | Reviewer Notes |
|------|--------|---------|----------------|----------------|
| PR #1 | `feat/database-and-models` | Initial raw `sqlite3` schema | **Revised (Changes Requested)** | Reviewer requested replacing raw `sqlite3` queries with **SQLAlchemy ORM** for type-safe relationships and cleaner testability. Revised and re-committed as `feat(orm): add SQLAlchemy ORM models and Pydantic schemas`. |
| PR #2 | `feat/design-patterns-and-services` | Four GoF patterns + `PharmacyService` | **Accepted** | Clean separation of concerns; `# DESIGN PATTERN:` comments clearly document each pattern. |
| PR #3 | `feat/pytest-tdd-suite` | PyTest suite with `MagicMock` & coverage | **Accepted** | 10/10 tests passing with 94% coverage; repository dependency properly mocked. |
| PR #4 | `feat/react-tailwind-ui` | React + TailwindCSS v4 dashboard | **Accepted** | Production `vite build` passes cleanly; all 3 user workflows (Inventory, Billing, Analytics) verified. |

## 4.3 Merge Conflict Resolution Note

A deliberate merge conflict was triggered in `backend/app/config.py` between two concurrent feature branches:

1. `feat/config-tax-default` updated `DEFAULT_TAX_PERCENT` from `5.0` to `7.5` (keeping `DEFAULT_LOW_STOCK_THRESHOLD = 10` and `CURRENCY_SYMBOL = "$"`).
2. `feat/config-low-stock-threshold` updated `DEFAULT_LOW_STOCK_THRESHOLD` from `10` to `15` and `CURRENCY_SYMBOL` to `"USD $"` (keeping `DEFAULT_TAX_PERCENT = 5.0`).
3. Merging `feat/config-tax-default` into `main` succeeded cleanly, and merging `feat/config-low-stock-threshold` into `main` produced:
   `CONFLICT (content): Merge conflict in backend/app/config.py`
4. **Resolution**: Inspected conflict markers in `backend/app/config.py`, retained `DEFAULT_TAX_PERCENT = 7.5` from `feat/config-tax-default`, retained `DEFAULT_LOW_STOCK_THRESHOLD = 15` from `feat/config-low-stock-threshold`, standardized `CURRENCY_SYMBOL = "$"` for UI consistency, staged with `git add backend/app/config.py`, and committed (`merge: resolve conflict in config.py keeping 7.5% tax and 15-unit threshold`).

