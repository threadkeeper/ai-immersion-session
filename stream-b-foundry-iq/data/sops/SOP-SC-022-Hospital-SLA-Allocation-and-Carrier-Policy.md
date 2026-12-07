# SOP-SC-022: Hospital SLA Reallocation, Hub Capacity & Carrier Probation Policy

- **Document ID:** SOP-SC-022 (Version 2.8 — Synthetic Workshop Policy)
- **Effective Date:** 2026-10-01
- **Owner:** Global Supply Chain & Cold-Chain Distribution Control Tower (Harbor City)

---

## 1. Tier-1 Hospital Critical-Care SLA Reallocation

- **Tier-1 Hospitals** (e.g., Northstar General Hospital, Harbor Central Medical Center, Metro Health Network, Coastal Regional Hospital, EastCentral University Hospital) carrying **`Critical`** priority orders for Immunology, Respiratory, or Biologics have strict **12-hour to 24-hour SLA windows**.
- If a primary shipment is placed `OnHold` or `Delayed` due to a cold-chain excursion:
  1. Immediately check for an alternate **`Released`** batch of the same SKU (`productId`) at an unaffected North, West, or East Region plant.
  2. Dispatch emergency air/cold-van replenishment using a **Tier-A Qualified Carrier** (`Fabrikam Cold Express` for North Region, `Northwind BioLogistics` for Europe).
  3. Notify the Hospital Pharmacy Director within **2 hours** of quarantine lock with the replacement batch ID and ETA.

---

## 2. Cold-Storage Distribution Hub Capacity Rules

- **Green (`< 80%` utilization):** Normal inbound & outbound routing.
- **Amber (`80% – 85%` utilization):** Alert Regional Logistics Manager; prioritize outbound dispatch of oldest released batches (FEFO — First Expired, First Out).
- **Red (`> 85%` utilization):** Automatic overflow rerouting required! Redirect non-urgent inbound stock away from hubs exceeding 85% (for example, reroute Coastal Region overflow from `HUB-HBC-01` to `HUB-SCT-03` Southern Coast Cold Hub or `HUB-MTC-02` when below 85%).

---

## 3. Logistics Carrier Cold-Chain Probation Policy

- Any third-party logistics carrier accumulating **`>= 2` verified cold-chain excursions within any rolling 30-day period** is automatically placed on **Immediate Cold-Chain Probation**.
- While on probation, the carrier is **blocked from all Rx-Class A & Rx-Class B sterile cold-chain consignments** until a joint CAPA refrigeration audit is signed off by Contoso Pharma QA and Supply Chain Leadership.
- **Action Trigger:** Carriers with 3 excursions in 30 days (e.g., `CryoFreight Logistics` across `SHP-9002`, `SHP-9005`, and `SHP-9009`) require **immediate contract suspension** for cold-chain routes and full transition to `Fabrikam Cold Express` / `Northwind BioLogistics`.
