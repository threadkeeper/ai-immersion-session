# Standard L300 Fabric IQ Lab — Zava Retail

- **Step-by-Step PDF Guide:** **[`Microsoft-IQ-Zava-L300-Live-Demo-Walkthrough-Guide.pdf`](../../presentations/Microsoft-IQ-Zava-L300-Live-Demo-Walkthrough-Guide.pdf)** *(Pages 3–8)*.
- **Scenario:** **Zava Retail** (physical stores + e-commerce platform) unifying batch + real-time data into a governed **Fabric IQ** intelligence layer [1].
- **Executive Hook (CEO April):** *"Don't tell me about yesterday's stock outs — tell me before they happen."*
- **Exact Official Data & Accelerator Included:** Ships the MIT-licensed **`retail_ontology_package.iq`** (**50,977 rows**: 20,983 batch rows across 15 tables + 29,994 real-time Eventhouse rows across 3 KQL tables + 24 relationships) and **`fabriciq_ontology_accelerator-0.1.0-py3-none-any.whl`** — zero Skillable VM needed!

---

## 5-Exercise Official L300 Flow

| Exercise | Exact Files in Repo | What You Build & Verify |
|---|---|---|
| **Ex 01 · Workspace** | Fabric Portal | Create **`ws-zava-retail-fabric-iq`** attached to active **Fabric F-SKU capacity** |
| **Ex 02 · Lakehouse, Eventhouse & Data** | [`assets/retail_ontology_package.iq`](./assets/retail_ontology_package.iq)<br>[`assets/fabriciq_ontology_accelerator-0.1.0-py3-none-any.whl`](./assets/fabriciq_ontology_accelerator-0.1.0-py3-none-any.whl)<br>[`assets/Zava Black Friday Return Policy.docx`](./assets/Zava%20Black%20Friday%20Return%20Policy.docx)<br>[`notebooks/Generate Ontology Data.ipynb`](./notebooks/Generate%20Ontology%20Data.ipynb) | Create schema-enabled **`Retail_Lakehouse`** (`dbo`), upload the 3 assets to `Files/`, create **`Retail_Eventhouse`**, paste Query URI in Cell 3, and **Run all** → loads **15 `dbo.*` Delta tables (20,983 rows)** + **3 KQL tables (29,994 rows)** |
| **Ex 03 · Retail Ontology** | [`notebooks/Create Ontology from Package.ipynb`](./notebooks/Create%20Ontology%20from%20Package.ipynb) | Build **`Retail_Ontology`** (15 entities, 24 relationships, static Lakehouse + time-series Eventhouse bindings on `Product`, `Inventory`, `Forecast`) and inspect **Product → Properties / Bindings / Graph view** |
| **Ex 04 · Ontology Data Agent** | [`data-agent/ai-instructions-ontology.md`](./data-agent/ai-instructions-ontology.md)<br>[`data-agent/test-prompts.md`](./data-agent/test-prompts.md) | Create **`Ontology_DataAgent`**, attach `Retail_Ontology`, paste exact official instructions, **Publish**, and run all **5 official prompts** (verified top customer: `CUST000414` `$1,647.52`; lowest region: `REG000008` `$26,541.58`) |
| **Ex 05 · Operations Agent & Teams** | [`data-agent/operations-agent-config.md`](./data-agent/operations-agent-config.md) | Create **`OperationsAgent`** + **`Inventory_Action`** + **`Forecast_Activator`** Power Automate Teams Flow → run KQL `.ingest inline` (`FCST000627` conf `0.10`, `FCST000626` conf `0.00`) → click **Yes** in Teams |

---

## Quick Demo Checklist

1. Open **`ws-zava-retail-fabric-iq`** → confirm **`Retail_Lakehouse`** has `Files/retail_ontology_package.iq`, `fabriciq_ontology_accelerator-0.1.0-py3-none-any.whl`, and `Zava Black Friday Return Policy.docx`.
2. Create **`Retail_Eventhouse`** → copy **Query URI** from Eventhouse Details.
3. Open **`Generate Ontology Data`** notebook → confirm `Retail_Lakehouse` attached → paste Query URI into Cell 3 → **Run all** (~4 min) → refresh `Retail_Lakehouse` Tables & `Retail_Eventhouse` KQL DB.
4. Open **`Create Ontology from Package`** notebook → paste Query URI into Cell 2 → **Run all** (~2 min) → inspect **`Retail_Ontology`**.
5. Create & publish **`Ontology_DataAgent`** using [`ai-instructions-ontology.md`](./data-agent/ai-instructions-ontology.md) and test prompts from [`test-prompts.md`](./data-agent/test-prompts.md).
6. Configure **`OperationsAgent`** + **`Forecast_Activator`** Teams flow using [`operations-agent-config.md`](./data-agent/operations-agent-config.md), then run the `.ingest inline` KQL command to fire a live **Teams** alert!

---

## References
1. [Microsoft Official TechLab — Building Intelligent Solutions with Microsoft Fabric IQ](https://github.com/microsoft/TechLab-Building-Intelligent-Solutions-with-Microsoft-Fabric-IQ)
2. [Microsoft Learn — Fabric IQ Overview & Ontology Documentation](https://learn.microsoft.com/fabric/iq/overview)
