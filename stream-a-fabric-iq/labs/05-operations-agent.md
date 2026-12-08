# Exercise 05: Real-Time Operations Agent (Fabric IQ)

**Estimated Time:** 15 minutes  
**Goal:** Configure a Microsoft Fabric **Operations Agent** connected to your `ContosoColdChainEH` Eventhouse to monitor cold-chain sensor readings, detect excursions or low-confidence anomalies, and recommend action on its **five-minute evaluation cadence**. [1]

- **Prerequisites:** Fabric-enabled capacity (**trial capacities unsupported**), Operations Agent / Copilot tenant settings enabled, and the populated KQL database from [Exercise 02](./02-eventhouse-and-realtime.md). [1]

---

## Step 1: Create the Operations Agent

1. In your workspace (`ws-pharma-<NN>-fabric-iq`), click **+ New item** → select **Operations agent** (under Real-Time Intelligence / Fabric IQ).
2. Name it: **`Contoso_ColdChain_Ops_Agent`** and click **Create**.

---

## Step 2: Connect Streaming Data & Define Monitoring Rules

1. In **Agent setup**, add the **`ContosoColdChainEH` KQL database** under **Knowledge Source**. The source is the database; specify the **table and field mappings in the instructions**, rather than looking for a table picker. [1][3]
2. Before generation, run these queries separately against that database:

```kql
ColdChainTelemetry
| getschema
| project ColumnName, ColumnType
```

```kql
ColdChainTelemetry
| top 1 by EventTimestamp desc
| project EventTimestamp, ShipmentId, BatchId, SensorId,
          RouteSegment, TemperatureC, ConfidenceScore
```

   - **Expected:** `EventTimestamp` as `datetime`; identifiers and `RouteSegment` as `string`; `TemperatureC` and `ConfidenceScore` as `real`; at least **one row**.
   - **Missing table, columns, or rows:** resolve the data load in [Exercise 02](./02-eventhouse-and-realtime.md) before generating a playbook.
   - **Successful queries:** proof of access for the signed-in user, **not** proof that the agent creator has access; the agent uses its **creator's delegated permissions**. [1][2]

3. In the agent's instructions, paste the following specification. The separate **operational** and **semantic** sections follow Microsoft's recommended pattern. [2]

```text
*** Operational Instructions ***
Monitor Contoso Pharma cold-chain telemetry readings in the KQL database
ContosoColdChainEH, physical table ColdChainTelemetry.

Evaluate each new telemetry row independently. Do not average readings or
discard an excursion because a later reading is normal.

1. Temperature Excursion: raise a HIGH-PRIORITY alert when the row's
   TemperatureC column is greater than 8.0.
2. Freezing Risk: raise a HIGH-PRIORITY alert when the row's
   TemperatureC column is less than 2.0.
3. Sensor Integrity Anomaly: raise a HIGH-PRIORITY alert when the row's
   ConfidenceScore column is less than 0.70.

For each matching row, include EventTimestamp, ShipmentId, BatchId, SensorId,
RouteSegment, TemperatureC, and ConfidenceScore from that same row.
Recommend placing the batch on QA Quarantine Hold per SOP-CC-001 and
notifying the Harbor City QA Duty Officer. This is a recommendation, not
an instruction to modify a batch record or contact a separate recipient.

*** Semantic Instructions ***
1. ColdChainTelemetry is a flat physical KQL table, not a stream name,
   ontology entity, function, or materialized view. Each row is one reading.
2. The monitored object is an individual reading. Its string identifier
   must use this exact valid KQL expression:
   strcat(SensorId, "|", tostring(EventTimestamp))
   The reporting sensor is identified by ColdChainTelemetry.SensorId
   (string). A sensor can produce many readings.
3. Reading time comes directly from ColdChainTelemetry.EventTimestamp
   (datetime, UTC). Ingestion arrival time is available through
   ingestion_time().
4. Product temperature in degrees Celsius comes directly from
   ColdChainTelemetry.TemperatureC (real). No unit conversion is needed.
   Use this same column for both temperature rules and alert messages.
5. ShipmentId comes directly from ColdChainTelemetry.ShipmentId (string).
6. BatchId comes directly from ColdChainTelemetry.BatchId (string).
7. SensorId in alert messages comes directly from
   ColdChainTelemetry.SensorId (string).
8. The route at reading time comes directly from
   ColdChainTelemetry.RouteSegment (string).
9. Sensor integrity comes directly from ColdChainTelemetry.ConfidenceScore
   (real, 0 to 1). It is a stored value, not a calculated score.
   Use this same column for the integrity rule and alert messages.
10. All alert fields are columns on the same ColdChainTelemetry row.
    No joins, lookups, JSON extraction, or ontology mappings are needed.
11. Use this valid KQL source projection, including the reading identifier
    Id and the ingestion-arrival timestamp Timestamp:
    ColdChainTelemetry
    | project Id = strcat(SensorId, "|", tostring(EventTimestamp)),
              Timestamp = ingestion_time(),
              EventTimestamp, ShipmentId, BatchId, SensorId,
              RouteSegment, TemperatureC, ConfidenceScore
12. Do not use format_datetime(EventTimestamp, "o"). Kusto does not support
    that .NET round-trip format specifier. Use tostring(EventTimestamp).
13. Apply the runtime-supplied monitoring window to ingestion_time().
    Do not hard-code calendar dates. When validating generated queries,
    use a test window containing actual records from this database.
```

4. **Notifications:** by default, Teams recommendations go to the **agent creator**; additional actions are optional. Including a QA officer in a recommendation does **not** configure delivery to that person. [1][2]
5. Select **Save** → **Generate Playbook**. Before selecting **Start**, review the generated **properties, field bindings, and all three rules**. [1]
   - **Strict thresholds:** `TemperatureC > 8.0`, `TemperatureC < 2.0`, `ConfidenceScore < 0.70`; values exactly **8.0**, **2.0**, and **0.70** do not trigger their respective rules.
   - **Per-row logic:** no averaging or latest-only aggregation that hides earlier excursions.
   - **Generated KQL:** copy each rule's query into a KQL Queryset; replace generated `startTime` / `endTime` parameters with test timestamps before execution. [1]

### If "No playbook generated" still reports missing fields

- **Do not reload a populated table or repeatedly retry the same prompt.**
- In the agent's **Copilot chat**, request: `Inspect my connected KQL database. List the tables and columns you can access, then explain how ColdChainTelemetry.TemperatureC and ColdChainTelemetry.SensorId map to the monitoring properties.` [1]
- Check the database's **Query insights** for the generator's queries and errors; verify **creator access** if queries fail with authorization errors. [2]
- **Verified generation failure:** `SEM0255: format_datetime(): failed to parse format string in argument #2` from generated `format_datetime(EventTimestamp, "o")`. Schema discovery succeeded, but invalid reading-ID KQL surfaced as missing field mappings. Use the explicit **`tostring(EventTimestamp)` identifier expression** above; Kusto requires supported datetime format tokens, not the .NET `"o"` specifier. [4]
- **All fields still unresolved despite successful source queries:** capture the generation error and query failures for investigation; the prompt alone does not establish whether source access or model grounding failed.
- **Programmatic diagnostics:** the documented Operations Agent MCP exposes source inspection, generation status, playbook rules, and regeneration tools. Inspect the returned rule bindings, not only a completion status. [3]

---

## Step 3: Trigger & Observe a Live Anomaly

1. Open [**`01_load_eventhouse_telemetry`**](../notebooks/01_load_eventhouse_telemetry.ipynb).
   - **Fresh Spark session:** run the **first setup code cell** to initialize the connection and shared telemetry schema.
   - **Do not rerun the bulk-load cell**; no need to append another million rows.
   - Run the final **Live Demo Trigger** code cell to append **one** fresh anomaly for `SHP-9002` at `12.6°C` with `ConfidenceScore = 0.38`.
2. Return to **`Contoso_ColdChain_Ops_Agent`** → select **Activity log** in the side navigation pane.
3. Observe the Operations Agent on its **5-minute evaluation cadence**, not immediate per-event delivery. Run the trigger after **Start**; the bulk-load data may already be hours old. [1][2]
   - Detect the live excursion
   - Reason over your Playbook rules
   - Emit a structured alert with Batch ID, Route Segment, and SOP-CC-001 quarantine recommendation!

---

## 🎉 Stream A Complete!

You have built a complete **Microsoft Fabric IQ** operational intelligence layer:
- Unified batch + streaming data in **OneLake** (`Contoso_Pharma_Lakehouse` + `ContosoColdChainEH`)
- Governed **Ontology + Graph** (`ContosoPharmaSupplyChainOntology`)
- Natural-language **Fabric Data Agent** (`Contoso_SupplyChain_Data_Agent`)
- Proactive **Operations Agent** (`Contoso_ColdChain_Ops_Agent`)

➡️ **Ready to connect unstructured regulatory SOPs & multi-agent orchestration?**  
Proceed to **[Stream B — Microsoft Foundry IQ](../../stream-b-foundry-iq/README.md)**!

## References

1. [Create and configure operations agents](https://learn.microsoft.com/en-us/fabric/real-time-intelligence/operations-agent)
2. [Operations agent best practices and limitations](https://learn.microsoft.com/en-us/fabric/real-time-intelligence/operations-agent-limitations)
3. [Remote MCP server for operations agents](https://learn.microsoft.com/en-us/fabric/real-time-intelligence/mcp-remote-operations-agent)
4. [Kusto format_datetime() supported format elements](https://learn.microsoft.com/en-us/kusto/query/format-datetime-function)
