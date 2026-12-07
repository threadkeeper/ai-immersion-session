# Stream A — Microsoft Fabric IQ Hands-On Lab

> **Looking for the non-pharma Standard Microsoft L300 Retail track?** See [`standard-l300-zava-retail/fabric-iq/`](../standard-l300-zava-retail/fabric-iq/README.md) (15 Zava Retail entities, zero healthcare domain specifics).

**Scenario:** *100% Synthetic Contoso Healthcare Manufacturing & Cold-Chain Supply Chain* (`ContosoVax-A`, `ContosoOptix`, `ContosoDerma`, `ContosoBioPen`)  
**Estimated Time:** 30 min (Live Deep Dive Walkthrough) · 75–90 min (Full Hands-On Build)

In this stream, you build an end-to-end **Microsoft Fabric IQ** foundation that turns fragmented manufacturing, logistics, and real-time cold-chain sensor data into a **governed business ontology**, a **multi-hop graph database**, a **Fabric Data Agent**, and a **real-time Operations Agent**.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    subgraph OneLake["Microsoft Fabric · OneLake"]
        LH["Lakehouse (Batch Data)<br/>7 Delta Tables"]
        EH["Eventhouse (Streaming KQL)<br/>ColdChainTelemetry"]
    end

    subgraph FabricIQ["Fabric IQ Workload"]
        ONT["ContosoPharmaSupplyChainOntology<br/>7 Entity Types · 7 Relationships"]
        GRAPH["Fabric Graph Database<br/>Multi-Hop GQL Queries"]
    end

    subgraph Agents["Operational AI Agents"]
        DA["Fabric Data Agent<br/>Grounded on Ontology"]
        OA["Fabric Operations Agent<br/>Real-Time Anomaly Alerts"]
    end

    LH --> ONT
    EH --> ONT
    ONT --> GRAPH
    ONT --> DA
    EH --> OA
    OA --> TEAMS["Microsoft Teams Alert"]
    DA --> FOUNDRY["Microsoft Foundry IQ<br/>(Stream B Federation)"]
```

---

## 📋 Lab Modules

| # | Exercise | Description | Estimated Time |
|---|---|---|---|
| **01** | [Workspace & Lakehouse](./labs/01-workspace-and-lakehouse.md) | Open your Fabric workspace, create `Contoso_Pharma_Lakehouse`, and run the PySpark generator notebook to create all 7 Delta tables | 15 min |
| **02** | [Eventhouse & Real-Time Telemetry](./labs/02-eventhouse-and-realtime.md) | Create `ContosoColdChainEH` Eventhouse and ingest live cold-chain temperature telemetry + anomaly records | 15 min |
| **03** | [Fabric IQ Ontology & Graph](./labs/03-ontology-and-graph.md) | Run the Fabric REST API notebook to deploy `ContosoPharmaSupplyChainOntology`, inspect the visual canvas, and run multi-hop GQL queries | 20 min |
| **04** | [Fabric Data Agent](./labs/04-fabric-data-agent.md) | Create a Fabric Data Agent grounded on your Ontology, paste curated AI Instructions, and run natural-language supply-chain queries | 15 min |
| **05** | [Operations Agent](./labs/05-operations-agent.md) | Build an Operations Agent monitoring `ColdChainTelemetry` for excursions and low-confidence readings with automated alerts | 15 min |

---

## 📂 Assets in This Folder

- **[`notebooks/00_generate_pharma_data.ipynb`](./notebooks/00_generate_pharma_data.ipynb)** — Generates deterministic, realistic Contoso Pharma Delta tables (`manufacturing_site`, `product`, `production_batch`, `distribution_hub`, `shipment`, `hospital_customer`, `customer_order`) + a `data_verification` summary table.
- **[`notebooks/01_load_eventhouse_telemetry.ipynb`](./notebooks/01_load_eventhouse_telemetry.ipynb)** — Streams synthetic cold-chain temperature telemetry into your Fabric Eventhouse KQL database and injects controlled excursion anomalies.
- **[`notebooks/02_create_pharma_ontology.ipynb`](./notebooks/02_create_pharma_ontology.ipynb)** — Programmatically builds and deploys the complete Fabric IQ Ontology (Entity Types, Data Bindings, Relationship Types, Contextualizations) via the Fabric REST API.
- **[`ontology/contoso-pharma-ontology.rdf`](./ontology/contoso-pharma-ontology.rdf)** — Portable RDF/XML ontology definition you can also open directly in [Microsoft Ontology Playground](https://microsoft.github.io/Ontology-Playground/).
- **[`ontology/gql-sample-queries.md`](./ontology/gql-sample-queries.md)** — Ready-to-run multi-hop GQL queries.
- **[`data-agent/ai-instructions.md`](./data-agent/ai-instructions.md)** & **[`data-agent/test-prompts.md`](./data-agent/test-prompts.md)** — Curated AI Instructions and verified demo prompts.
