# SOP-CC-001: Cold-Chain Temperature Excursion & Quarantine Protocol

- **Document ID:** SOP-CC-001 (Version 4.2 — Synthetic Workshop Policy)
- **Effective Date:** 2026-09-01
- **Owner:** Global Sterile Quality Assurance & Cold-Chain Logistics (Harbor City Hub)
- **Applies To:** All `2°C–8°C` cold-chain vaccines, sterile ophthalmic solutions, dermatology biologics, and respiratory vials shipped from Harbor City, Bayview, Westbridge, and Oakridge.

---

## 1. Temperature Bands & Excursion Classification

| Severity Level | Condition | Immediate Mandatory Action |
|---|---|---|
| **Normal Operating Range** | `2.0°C – 8.0°C` continuously | Standard automated release upon delivery receipt. |
| **Level 1 — Minor Excursion** | `8.1°C – 10.0°C` for `< 4 hours` | Place consignment on **Temporary Administrative Hold**; Quality Assurance reviews cumulative Mean Kinetic Temperature (MKT) within 12 hours. |
| **Level 2 — Major Excursion** | `10.1°C – 15.0°C` (any duration) **OR** `8.1°C – 10.0°C` for `>= 4 hours` | **Immediate Physical & ERP Quarantine Lock within 4 hours.** Notify the **Harbor City QA Duty Officer** (`qa-duty-harbor@contosopharma.example`) immediately. Product may **NOT** be administered to patients unless stability data and Qualified Person (QP) sign-off explicitly authorize release. |
| **Level 3 — Critical Excursion / Freeze Breach** | `> 15.0°C` **OR** `< 2.0°C` (freezing risk) | **Automatic Batch Rejection & Destruction Hold.** Mandatory NRA / ERA regulatory deviation filing under `SOP-REG-009` within 24 hours. |

---

## 2. Product-Specific Sensitivity Rules

- **ContosoVax-A Cold-Chain Vial (`PROD-VAC-01`):** Thermally sensitive cold-chain vaccine formulation loses stability above `10.0°C` and below `2.0°C`. Any peak above `10.0°C` (such as `11.4°C`) requires immediate Level 2 Quarantine, mandatory potency + visual integrity lab stability testing, and a minimum **72-hour QA Quarantine Investigation Window** before disposition.
- **ContosoBioPen Cold-Chain (`PROD-BIO-04`):** Biologic peptide loses potency rapidly above `12.0°C`. Any excursion `>= 12.0°C` triggers **immediate Level 2/3 escalation**, suspension of onward hospital delivery, and replacement stock dispatch from a verified hub within the hospital's SLA window.

---

## 3. Sensor Integrity & Tamper Anomalies

If any IoT temperature logger reports a telemetry **`ConfidenceScore < 0.70`**, treat the consignment as a **Presumed Level 2 Major Excursion** until secondary calibrated witness-logger data is verified by QA Engineering. Never clear a shipment solely on an unverified low-confidence sensor reading.
