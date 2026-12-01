# 1. Requirements and Process Model

## 1.1 Functional Requirements

| ID | Requirement |
|----|-------------|
| FR-1 | **Storage Management**: The system shall allow creating Racks (room temperature `15°C–25°C`) and Refrigerators (cold chain `2°C–8°C`), each containing named slots. |
| FR-2 | **Medicine Placement**: The user shall add medicines with name, type (Tablet, Syrup, Injection, Insulin, Capsule, Ointment, Drops), unit price, quantity, low-stock threshold, and refrigeration flag into a specific slot. |
| FR-3 | **Cold-Chain Validation**: The system shall reject placing a medicine marked `requires_refrigeration = true` into a Room-Temperature Rack slot. |
| FR-4 | **Stock Replenishment**: The user shall restock existing medicines in their assigned slot, increasing the available count. |
| FR-5 | **Point-of-Sale & Billing**: When selling medicines, the system shall validate available stock, decrease the slot medicine count, apply optional discount/tax, and generate an itemized bill. |
| FR-6 | **Low-Stock Alerts**: When a sale causes a medicine's count to fall at or below its threshold, the system shall emit a low-stock alert. |
| FR-7 | **Daily Sales Tracking**: The system shall compute daily total revenue, total units sold, total bills, and per-medicine sold counts and revenue. |
| FR-8 | **Top-Sold Summary (Day / Week / Month)**: The system shall rank the most sold medicines over a day, week, or month and flag items needing restock. |

## 1.2 Non-Functional Requirements

| Category | Requirement |
|----------|-------------|
| **Reliability & Integrity** | Foreign-key constraints and `CHECK` constraints (`unit_price > 0`, `quantity >= 0`) enforced in SQLite via SQLAlchemy ORM. |
| **Maintainability** | Layered architecture (Router -> Service -> Repository -> ORM) with Gang-of-Four design patterns and 94% PyTest coverage. |
| **Usability** | Responsive React + TailwindCSS v4 interface with clear cold-chain badges, toast feedback, and 3-tab navigation. |
| **Performance** | Local SQLite queries and Vite-bundled React UI respond in under 50 ms for typical shop inventory sizes. |

## 1.3 User Stories & Use Cases

- **US-1 (Pharmacist - Storage)**: *As a pharmacist, I want to organize racks and refrigerators into labeled slots so that every medicine has a physical location.*
- **US-2 (Pharmacist - Cold Chain)**: *As a pharmacist, I want the system to block placing insulin in a room-temperature rack so that temperature-sensitive stock is never spoiled.*
- **US-3 (Cashier - Billing)**: *As a cashier, I want to add medicines to a bill, apply discounts/tax, and automatically deduct inventory counts so that billing and stock stay synchronized.*
- **US-4 (Shop Owner - Analytics)**: *As a shop owner, I want to view daily sales and the most-sold medicines for the day, week, or month so that I know which medicines to restock first.*

## 1.4 Prototype / UI Mockup

```text
+-------------------------------------------------------------------+
| [Pill] PharmaCare       [Inventory & Slots] [Sell & Billing] [Analytics]
+-------------------------------------------------------------------+
| + Add Medicine to Slot           | + Add Rack or Refrigerator     |
| Name: [Insulin        ] [Insulin]| Name: [Fridge 2     ] [FRIDGE] |
| Price:[45.00] Qty:[18]           | Slots:[F4, F5               ]  |
| Slot: [[FRIDGE] Fridge 1 -> F1]  |              [Create Unit]     |
| [x] Requires Refrigeration  [Save]|                               |
+-------------------------------------------------------------------+
| Racks & Refrigerators                                             |
| +-------------------------+  +----------------------------------+ |
| | Rack A (15-25°C) [RACK] |  | Fridge 1 (2-8°C) [REFRIGERATOR]  | |
| | Slot A1:                |  | Slot F1:                         | |
| |  Paracetamol  120 pcs   |  |  Insulin Glargine  18 pcs        | |
| +-------------------------+  +----------------------------------+ |
+-------------------------------------------------------------------+
```

## 1.5 Chosen Process Model: Agile (Iterative Sprints)

We adopted the **Agile** process model, delivering the system in short, testable vertical slices (ORM models -> Design Patterns & Services -> FastAPI Endpoints -> PyTest TDD Suite -> React UI).

**Justification**:
1. **Evolving Requirements**: Pharmacy rules (cold-chain constraints, tax/discount rules, restock thresholds) benefit from rapid feedback and iterative refinement (e.g., switching to SQLAlchemy ORM cleanly during Sprint 1).
2. **Continuous Verification**: Each sprint produced working, tested code merged via feature branches, reducing integration risk compared to Waterfall.

