# PharmaCare — Pharmacy Inventory & Billing Management System

A full-stack pharmacy shop inventory management, cold-chain slot organization, point-of-sale billing, and sales analytics application built with **FastAPI**, **SQLAlchemy ORM (SQLite)**, **React**, and **TailwindCSS v4**.

## Features

- **Rack & Refrigerator Slot Organization**: Organize medicines into Racks (`15°C - 25°C`) and Refrigerators (`2°C - 8°C`), each with named slots (e.g., `A1`, `F1`).
- **Cold-Chain Validation**: Prevents storing refrigerated medicines (e.g., Insulin, Vaccines) in room-temperature racks.
- **Medicine Stock & Pricing**: Add medicines to specific slots with medicine type, unit price, initial count, and low-stock threshold; restock any item in one click.
- **Selling & Billing**: Point-of-Sale cart deducts sold quantities from slots, applies configurable discounts and taxes, generates itemized bills, and emits low-stock alerts.
- **Daily Sales & Top-Sold Summaries**: View today's total revenue, units sold, and per-medicine breakdown, plus **Day / Week / Month** top-selling medicine rankings with restock recommendations.

## Tech Stack

- **Backend**: Python 3.12, FastAPI, SQLAlchemy 2.0 ORM, SQLite, Pydantic
- **Frontend**: React 19, Vite 6, TailwindCSS v4 (`@tailwindcss/vite`), Lucide Icons
- **Testing (Self-Directed Tool)**: PyTest, `pytest-cov`, `unittest.mock`, FastAPI `TestClient`
- **Process Model**: Agile (Iterative Sprints via feature branches)

## Project Structure

```text
lab06/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI entry point & lifespan seeding
│   │   ├── database.py              # SQLAlchemy ORM engine & SessionLocal
│   │   ├── config.py                # Pharmacy configuration defaults
│   │   ├── seed.py                  # Initial racks, fridge & sample medicines
│   │   ├── models/
│   │   │   ├── orm_models.py        # SQLAlchemy ORM entities
│   │   │   └── schemas.py           # Pydantic request/response schemas
│   │   ├── patterns/
│   │   │   ├── storage_factory.py   # Factory Method (Creational)
│   │   │   ├── billing_decorator.py # Decorator (Structural)
│   │   │   ├── summary_strategy.py  # Strategy (Behavioral)
│   │   │   └── stock_observer.py    # Observer (Behavioral)
│   │   ├── repositories/
│   │   │   └── pharmacy_repo.py     # SQLAlchemy ORM data access
│   │   ├── services/
│   │   │   └── pharmacy_service.py  # Business logic & pattern orchestration
│   │   └── routers/
│   │       └── pharmacy_router.py   # REST API endpoints
│   └── tests/
│       ├── test_patterns.py
│       ├── test_service_with_mocks.py
│       └── test_api_integration.py
├── frontend/                        # React + Vite + TailwindCSS v4 UI
└── docs/                            # SWE deliverables & UML diagrams
```

## Setup & Running Locally

### 1. Backend (FastAPI + SQLite ORM)

```bash
cd backend
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --reload --port 8000
```

API docs (Swagger/OpenAPI) are available at `http://127.0.0.1:8000/docs`.

### 2. Frontend (React + TailwindCSS v4)

```bash
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173` in your browser.

### 3. Running Tests & Coverage (PyTest)

```bash
cd backend
.venv/bin/pytest -v --cov=app --cov-report=term-missing
```

Latest result: **10 passed, 94% total coverage**.

## Documentation Index

- [Requirements & Agile Process Model](docs/REQUIREMENTS_AND_PROCESS.md)
- [Design Patterns & UML Class Diagram](docs/DESIGN_PATTERNS.md)
- [Software Testing, Mocking & PyTest Learning](docs/TESTING_AND_TOOLS.md)
- [Configuration Management & Git Workflow](docs/GIT_WORKFLOW.md)

