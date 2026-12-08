# Official L300 Lab 1 (Exercise 05) — Operations Agent Configuration & Live KQL Commands

## 1. Item & Action Names
- **Operations Agent:** `OperationsAgent`
- **Knowledge Source:** `Retail_Eventhouse` (KQL database `Retail_Eventhouse`, table `forecasts`)
- **Custom Action Name:** `Inventory_Action`
- **Custom Action Description:**
  ```text
  Inventory action is a custom action. While action is required, Activator will trigger this action to send a message/email to the authorized operation team
  ```
- **Activator Item Name:** `Forecast_Activator`

---

## 2. Business Goal (Paste Into Operations Agent)
> **GA note (verified live):** the current Operations Agent UI/API merges goal and instructions into one **Instructions** field — paste Section 2 first, then Section 3. The playbook is **portal-generated** (`Generate playbook`); the item API rejects an empty playbook, so this step cannot be scripted.
```text
Enable proactive, AI-driven sales intelligence to:
- Detect low confidence and unreliable forecasts.
- Identify sudden demand spikes or drops.
- Ensure timely and accurate forecast availability.
- Support proactive inventory and supply planning.
```

---

## 3. Agent Instructions (Paste Into Operations Agent)
```text
Objective:
Monitor the forecasts table in Eventhouse to evaluate forecast accuracy, detect anomalies in demand predictions, and track forecast confidence.
Provide structured alerts with recommended actions.

Knowledge Data Source:
Database: Retail_Eventhouse
Table: forecasts
Columns: fcst_id, fcst_units, fcst_amt, fcst_conf_pct, ts

Monitoring Logic:
   IF fcst_conf_pct < 0.15 THEN
       Classify the Risk Level as "Critical" and Generate immediate alert and Indicate "Low Confidence Forecast"
   IF fcst_conf_pct < 0.70 THEN
       Classify the Risk Level as "High Risk" and Generate immediate alert and Indicate "Average Confidence Forecast"
   IF none of the above conditions met THEN
        Classify the Risk Level as "Normal" and do not generate any alert
   CONTINUE Monitoring

Alert Requirements:
For each Critical, High Risk, or High Opportunity event, send alerts including:
    fcst_id
    fcst_units
    fcst_amt
    fcst_conf_pct
    Risk Level
    Alert Message (e.g., forecast low confidence / Sales Spike / No Activity)
```

---

## 4. Power Automate / Activator Teams Flow Settings
- **Trigger:** `When an activator rule is triggered` → paste copied Activator **Connection String** → Sign in.
- **Action:** Microsoft Teams → **Post message in a chat or channel**:
  - **Post as:** `Flow bot`
  - **Post in:** `Chat with Flow bot`
  - **Recipient:** Your signed-in UPN (`admin@...`)
  - **Message:** `Hi Mark, as per your advice, we have increased the stock count for the product.`
- **Save** flow → return to Fabric → **Apply** → **Generate playbook** → **Save** → **Start**.
- In Microsoft Teams (`https://teams.microsoft.com`), go to **Apps** → search **`Fabric operations agent`** → **Add** → **Open**.

---

## 5. Live KQL Anomaly Injection & Verification (KQL Queryset)

### Option A — Exact Official L300 KQL Command
```kql
.ingest inline into table forecasts <|
"FCST000627", 60, 75.25, 0.10, datetime(2025-12-30T10:50:00)
"FCST000626", 55, 66.5, 0.00, datetime(2026-01-30T10:50:00)
```

### Option B — Current-Timestamp Variant (Recommended if Playbook Filters on Recent `ts`)
Replace the timestamps with current UTC ISO time (e.g., `2026-12-08T10:50:00Z`) if your generated playbook checks `ts > ago(15m)` in addition to `ingestion_time()`:
```kql
.ingest inline into table forecasts <|
"FCST000627", 60, 75.25, 0.10, datetime(2026-12-08T10:50:00)
"FCST000626", 55, 66.5, 0.00, datetime(2026-12-08T10:51:00)
```

### Verification Query (Highlight ONLY These 2 Lines Before Clicking Run!)
```kql
forecasts
| where ingestion_time() > ago(5m)
```

- Wait for the Operations Agent's **5-minute evaluation cadence** → open **Fabric operations agent** chat in Microsoft Teams → click **Yes** to trigger `Inventory_Action`!
