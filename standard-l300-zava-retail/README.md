# Standard Microsoft L300 Labs — Zava Retail (Fabric IQ & Foundry IQ)

- **Purpose:** Self-contained, 100% synthetic **Zava Retail (Holiday Sales & Home Improvement)** implementation aligned directly to Microsoft's official L300 TechLabs [1][2] — zero pharmaceutical domain content, zero Skillable VM dependencies.
- **Why keep both tracks side by side:** Lets you compare the **Standard Zava Retail L300 track** (`standard-l300-zava-retail/`) alongside the **Sanitized Contoso Synthetic Healthcare track** (`stream-a-fabric-iq/` + `stream-b-foundry-iq/`) and pick the cleanest "art of the possible" platform story before presenting.

---

## Side-by-Side Comparison

| Dimension | Standard L300 (`standard-l300-zava-retail/`) | Sanitized Contoso (`stream-a-fabric-iq/` & `stream-b-foundry-iq/`) |
|---|---|---|
| **Domain** | **Zava Retail** — Home Improvement, Paint, Hardware & Holiday Sales | **Contoso Pharma** — 100% synthetic cold-chain supply chain (`ContosoVax-A`, `ContosoOptix`, `NRA/ERA`) |
| **Risk of Domain Distraction** | **Zero** — completely unrelated to regulated pharma operations | **Low** — synthetic products/regions/regulators, still pharma-adjacent |
| **Fabric IQ Coverage** | **15 retail entities**, `Retail_Lakehouse`, Eventhouse `forecasts`/`demand_signals`, `Retail_Ontology` + Graph, `Retail_DataAgent`, **Operations Agent + Teams alert** [1] | **7 domain tables**, Lakehouse, Eventhouse cold-chain telemetry, Ontology + 4-hop GQL, Data Agent, Operations Agent |
| **Foundry IQ Coverage** | **Zava Black Friday Return Policy** + 3 retail policies, Azure AI Search KB, Fabric federation, **Supervisor + 3 Specialists** (`Sales-Associate`, `Rewards-Campaign`, `Inventory`), YAML workflow & 4-test guardrails [2] | 5 synthetic SOPs, Azure AI Search KB, Fabric federation, Multi-Agent Supervisor + 3 Specialists, YAML workflow & 4-test guardrails |
| **Dependencies** | Runs directly on your own **Microsoft Fabric** & **Microsoft Foundry** tenant — **no `.whl` or Skillable VM required** | Runs directly on your own **Microsoft Fabric** & **Microsoft Foundry** tenant |

---

## Folders

1. **[Fabric IQ — Zava Retail L300 (`fabric-iq/`)](./fabric-iq/README.md)**
   - **Ex 1–2:** Workspace, `Retail_Lakehouse` (15 Delta tables) & Eventhouse streaming telemetry (`00_generate_zava_retail_data.ipynb`, `01_load_zava_eventhouse_telemetry.ipynb`).
   - **Ex 3:** `Retail_Ontology` + backing Graph via Fabric REST API (`02_create_zava_retail_ontology.ipynb`).
   - **Ex 4–5:** `Retail_DataAgent` (official Microsoft instructions & prompts) + **Operations Agent** forecasting alerts to Microsoft Teams.
2. **[Foundry IQ — Zava Retail Holiday Sales L300 (`foundry-iq/`)](./foundry-iq/README.md)**
   - **Ex 1–3:** Zero-key Entra ID policy upload & Azure AI Search Agentic Knowledge Base (`Zava Black Friday Return Policy` + 3 retail policies) federated with Fabric.
   - **Ex 4–6:** Official **`Supervisor-Agent`** routing to **`Sales-Associate-Agent`**, **`Rewards-Campaign-Agent`**, and **`Inventory-Agent`**, declarative **`FoundryIQ-Workflow`** YAML, and 4-test red-team/guardrails evaluation suite.

---

## References
1. [Microsoft Official TechLab — Building Intelligent Solutions with Microsoft Fabric IQ](https://github.com/microsoft/TechLab-Building-Intelligent-Solutions-with-Microsoft-Fabric-IQ)
2. [Microsoft Official TechLab — Building Intelligent Solutions with Microsoft Foundry IQ](https://github.com/microsoft/TechLab-Building-Intelligent-Solutions-with-Microsoft-Foundry-IQ)
