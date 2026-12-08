# Exercise 02: Eventhouse & Real-Time Cold-Chain Telemetry

**Estimated Time:** 15 minutes  
**Goal:** Build a Fabric Eventhouse (KQL Database) for real-time IoT cold-chain sensor telemetry and ingest both normal readings and a deliberate temperature excursion anomaly for our Operations Agent.

---

## Step 1: Create the Eventhouse

1. In your workspace (`ws-pharma-<NN>-fabric-iq`), click **+ New item** → select **Eventhouse**.
2. Name it: **`ContosoColdChainEH`** and click **Create**.
3. Wait ~20 seconds for Fabric to provision both the Eventhouse and its default KQL database (`ContosoColdChainEH`).
4. On the Eventhouse summary page, copy the **Query URI** (looks like `https://<cluster>.z<n>.kusto.fabric.microsoft.com`). You will paste this into the telemetry loader notebook.

---

## Step 2: Import and Run the Telemetry Loader Notebook

1. Return to your workspace and click **Import** → **Notebook** → **From this computer**.
2. Upload:
   ```
   stream-a-fabric-iq/notebooks/01_load_eventhouse_telemetry.ipynb
   ```
4. Open **`01_load_eventhouse_telemetry`**.
5. Leave `KUSTO_URI = ""` in Cell 1 to **auto-discover** `ContosoColdChainEH` in your workspace (or paste the Query URI manually).
6. Run the **first two code cells** *(keep the final **Live Demo Trigger** cell for Exercise 05)*.

The notebook will:
- Create the `ColdChainTelemetry` KQL table if it does not exist.
- Ingest **1,000,000** cold-chain IoT sensor events across active Contoso Pharma shipments (999,994 normal readings over 30 days + 6 controlled excursion anomalies).
- Inject an explicit **real-time excursion & low-confidence sensor anomaly** (`SHP-9002`, `11.4°C`, `ConfidenceScore = 0.42`) to trigger the Operations Agent in Exercise 05.

---

## Step 3: Validate Real-Time Data with KQL

1. Open your **`ContosoColdChainEH`** KQL Database → open the embedded **`ContosoColdChainEH_queryset`** *(or select `ColdChainTelemetry` → **Query with code**)*.
2. Run this KQL query to inspect active excursions:

```kql
ColdChainTelemetry
| where TemperatureC > 8.0 or ConfidenceScore < 0.70
| project EventTimestamp, ShipmentId, BatchId, SensorId, TemperatureC, ConfidenceScore, AlertStatus, RouteSegment
| order by EventTimestamp desc
```

3. Verify you see the excursion alerts for `SHP-9002` (Harbor Plant → Northstar Corridor), `SHP-9005` (Bayview → Metro Central), and `SHP-9009` (WestPort cold lane).

---

## ✅ Exercise 02 Checklist
- [ ] Created `ContosoColdChainEH` Eventhouse & KQL Database
- [ ] Ran `01_load_eventhouse_telemetry` and populated `ColdChainTelemetry`
- [ ] Confirmed temperature excursions & low-confidence alerts via KQL

➡️ **Next:** [Exercise 03: Fabric IQ Ontology & Multi-Hop Graph](./03-ontology-and-graph.md)
