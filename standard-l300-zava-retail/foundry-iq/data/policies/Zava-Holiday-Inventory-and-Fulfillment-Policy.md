# Zava Retail — Holiday Inventory, Stockout Prevention & Replenishment Policy

- **Policy ID:** ZAVA-INV-003 (Version 4.1 — Synthetic L300 Workshop Policy)
- **Owner:** Zava Supply Chain & Store Operations

---

## 1. Stockout Risk Classification

| Status | Trigger Rule | Mandatory Store & Hub Action |
|---|---|---|
| **StockoutRisk (Critical)** | `availableStock < 25%` of `reorderPoint` (e.g., `PRD-TLS-04` ProDrill at 11–14 units vs. 80 reorder point) | Trigger **Emergency Express Replenishment** from nearest regional hub under 85% utilization using a **Preferred Carrier** (`Fabrikam Freight Express`). |
| **LowStock (Warning)** | `availableStock` between `25% – 50%` of `reorderPoint` | Schedule next-day replenishment transfer; pause local store-level flash ads until stock recovers above 60%. |
| **Healthy** | `availableStock >= reorderPoint` | Standard automated replenishment cycle. |

---

## 2. Forecast Confidence & Operations Agent Escalation

- **Critical (`confidenceScore < 0.65`):** Flag as **Low Confidence Forecast**; alert Regional Inventory Planner in Microsoft Teams immediately and verify live POS `demand_signals` before committing bulk purchase orders.
- **High Risk (`0.65 <= confidenceScore < 0.80`):** Flag as **Average Confidence Forecast**; monitor daily sell-through and hold 20% safety buffer at the regional warehouse.

---

## 3. High-Return Inventory Adjustments

- When a SKU combines **high return volume (`> 10%` return rate)** with **low available stock** (e.g., `PRD-LGT-06` SmartGlow Wi-Fi Dimmer 4-Pack), **do NOT auto-restock returned units** as sellable inventory.
- Route returned units to **Vendor Firmware/QA Inspection**, temporarily cap online order promises, and shift promotional spend to healthy SKUs (`PRD-PNT-01`, `PRD-TLS-05`) until the vendor patch is verified.
