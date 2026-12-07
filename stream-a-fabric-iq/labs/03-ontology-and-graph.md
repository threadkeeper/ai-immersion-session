# Exercise 03: Build the Fabric IQ Ontology & Run Multi-Hop Graph Queries

**Estimated Time:** 20 minutes  
**Goal:** Programmatically create the **Contoso Pharma Supply Chain Ontology** (`ContosoPharmaSupplyChainOntology`) bound to your Lakehouse Delta tables using the Fabric Ontology REST API, inspect the visual graph canvas, and run multi-hop GQL queries.

> **Bonus Visual Exploration (2 min):** You can also upload [`ontology/contoso-pharma-ontology.rdf`](../ontology/contoso-pharma-ontology.rdf) into the free browser-based [Microsoft Ontology Playground](https://microsoft.github.io/Ontology-Playground/) to explore and customize the entity graph interactively!

---

## Step 1: Import and Run the Ontology Builder Notebook

1. In your workspace (`ws-pharma-<NN>-fabric-iq`), click **Import** → **Notebook** → **From this computer**.
2. Select:
   ```
   stream-a-fabric-iq/notebooks/02_create_pharma_ontology.ipynb
   ```
3. Open **`02_create_pharma_ontology`** and attach **`Contoso_Pharma_Lakehouse`** as the default Lakehouse (left Explorer pane → **+ Add data items** → **Existing data sources**).
4. Review Cell 3 (**User Parameters**):
   - `workspace_name = None` (auto-resolves your current workspace)
   - `lakehouse_name = "Contoso_Pharma_Lakehouse"`
   - `ontology_display_name = "ContosoPharmaSupplyChainOntology"`
5. Click **Run all**.

### What This Notebook Automates
Instead of clicking through 70+ manual UI fields, the notebook constructs the complete Fabric IQ Ontology definition payload and deploys it in one Fabric REST API call:
- **7 Entity Types:** `ManufacturingSite`, `Product`, `ProductionBatch`, `DistributionHub`, `Shipment`, `HospitalCustomer`, `CustomerOrder`
- **7 NonTimeSeries Data Bindings:** Mapped directly to `dbo.*` Delta tables in `Contoso_Pharma_Lakehouse`
- **7 Relationship Types + Contextualizations:** `manufactured_at`, `batch_of_product`, `shipped_in`, `routed_through`, `fulfilled_by`, `ordered_by`, `order_for_product`

---

## Step 2: Inspect the Ontology Canvas in Fabric

1. Return to your workspace and open **`ContosoPharmaSupplyChainOntology`**.
2. Explore the **Visual Model** canvas—verify all 7 entities and 7 relationship arrows are connected cleanly.
3. Click on **`Shipment`** → inspect its bound columns (`shipmentId`, `maxRecordedTempC`, `excursionFlag`, `carrierName`) and its incoming/outgoing relationships (`shipped_in`, `routed_through`, `fulfilled_by`).

> **Note on Graph Build Timing:** Fabric automatically builds the backing **Graph Database** for your Ontology in the background. On an F8/F16 capacity this typically takes **5–12 minutes**. While yours builds, you can either inspect the instructor's pre-built ontology in `ws-pharma-demo-fabric-iq` or move ahead to create your Data Agent shell in Exercise 04!

---

## Step 3: Run Multi-Hop GQL Queries

1. Once the ontology graph status shows **Ready / Completed**, open the **Graph Query** editor from the Ontology toolbar.
2. Copy and run the **4-hop Blast-Radius query** from [`ontology/gql-sample-queries.md`](../ontology/gql-sample-queries.md):

```gql
MATCH (h:HospitalCustomer)<-[:ordered_by]-(o:CustomerOrder)-[:fulfilled_by]->(s:Shipment)<-[:shipped_in]-(b:ProductionBatch)-[:manufactured_at]->(m:ManufacturingSite)
WHERE s.excursionFlag = 'YES'
RETURN
    h.customerName AS Hospital,
    h.tier AS Tier,
    o.orderId AS OrderId,
    o.priorityLevel AS Priority,
    s.shipmentId AS ShipmentId,
    s.maxRecordedTempC AS MaxTempC,
    b.batchId AS BatchId,
    b.qaStatus AS QAStatus,
    m.siteName AS ManufacturingSite
ORDER BY s.maxRecordedTempC DESC
```

3. **Discussion Prompt for Your Table:** *Compare this deterministic, auditable 4-hop GQL query with asking a raw LLM over CSVs. Which one would you put in front of a NRA or ERA GMP auditor?*

---

## ✅ Exercise 03 Checklist
- [ ] Deployed `ContosoPharmaSupplyChainOntology` via `02_create_pharma_ontology`
- [ ] Inspected the 7 entities and 7 relationships on the Fabric Ontology canvas
- [ ] Executed at least 2 multi-hop GQL queries from `gql-sample-queries.md`

➡️ **Next:** [Exercise 04: Create & Ground Your Fabric Data Agent](./04-fabric-data-agent.md)
