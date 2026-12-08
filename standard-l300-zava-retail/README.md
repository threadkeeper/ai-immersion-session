# Standard Microsoft L300 Labs — Zava Retail (Fabric IQ & Foundry IQ)

- **Step-by-Step PDF Walkthrough:** **[`presentations/Microsoft-IQ-Zava-L300-Live-Demo-Walkthrough-Guide.pdf`](../presentations/Microsoft-IQ-Zava-L300-Live-Demo-Walkthrough-Guide.pdf)** *(14-page click-by-click guide with exact scripts, full data counts, and 2026 zero-key portal checks)*.
- **Purpose:** Exact reproduction of both official Microsoft L300 Zava Retail TechLabs [1][2] with **full official dataset scale** (**50,977 Fabric rows** + **68-item Product Catalog** + **Joe Platinum 32.40% Loyalty** + **unencrypted Black Friday Return Policy**), runnable directly on your own **Microsoft Fabric** & **Microsoft Foundry** tenant with **zero Skillable VM dependency**.
- **Why keep both tracks side by side:** Compare the **Standard Zava Retail L300 track** (`standard-l300-zava-retail/`) alongside the **Sanitized Contoso Synthetic Healthcare track** (`stream-a-fabric-iq/` + `stream-b-foundry-iq/`) and pick the cleanest platform story before presenting.

---

## Side-by-Side Comparison

| Dimension | Standard L300 (`standard-l300-zava-retail/`) | Sanitized Contoso (`stream-a-fabric-iq/` & `stream-b-foundry-iq/`) |
|---|---|---|
| **Domain** | **Zava Retail** — Home Improvement, Paint, Hardware & Holiday Sales | **Contoso Pharma** — 100% synthetic cold-chain supply chain (`ContosoVax-A`, `ContosoOptix`, `NRA/ERA`) |
| **Risk of Domain Distraction** | **Zero** — completely unrelated to regulated healthcare operations | **Low** — synthetic products/regions/regulators, still pharma-adjacent |
| **Fabric IQ Coverage** | Exact official **`retail_ontology_package.iq`** (**20,983** batch rows across **15** Lakehouse tables + **29,994** Eventhouse KQL rows across **3** time-series tables), `fabriciq_ontology_accelerator` `.whl`, **`Retail_Ontology`** (**24 relationships**), **`Ontology_DataAgent`**, and **`OperationsAgent` → Teams** [1] | **7 domain tables**, Lakehouse, Eventhouse cold-chain telemetry, Ontology + 4-hop GQL, Data Agent, Operations Agent |
| **Foundry IQ Coverage** | Exact 3-source **`foundry-lab-knowledgebase`** (`customer-loyalty-data` Blob + 68-item `product-catalog-index` + OneLake `Zava Black Friday Return Policy.docx`), **`Supervisor-Agent`** → **`Sales-Associate-Agent`**, **`Rewards-Campaign-Agent`**, **`Inventory-Agent`**, `agents.py`, `FoundryIQ-Workflow.yaml`, `run_zava_workflow.py`, `Guardrail11` & Evals [2] | 5 synthetic SOPs, Azure AI Search KB, Fabric federation, Multi-Agent Supervisor + 3 Specialists, YAML workflow & 4-test guardrails |
| **Dependencies** | Runs directly on your own **Microsoft Fabric** & **Microsoft Foundry** tenant (MIT-licensed `.whl` & `.iq` included in repo) | Runs directly on your own **Microsoft Fabric** & **Microsoft Foundry** tenant |

---

## Folders

1. **[Fabric IQ — Zava Retail L300 (`fabric-iq/`)](./fabric-iq/README.md)**
   - **Assets (`fabric-iq/assets/`):** Official MIT-licensed `retail_ontology_package.iq` (50,977 rows), `fabriciq_ontology_accelerator-0.1.0-py3-none-any.whl`, and clean unencrypted `Zava Black Friday Return Policy.docx`.
   - **Notebooks (`fabric-iq/notebooks/`):** Exact official `Generate Ontology Data.ipynb`, `Create Ontology from Package.ipynb`, and `Generate Lakehouse Data.ipynb`.
   - **Agents (`fabric-iq/data-agent/`):** Exact verbatim `ai-instructions-ontology.md`, `ai-instructions-lakehouse.md`, `operations-agent-config.md` (with KQL `.ingest inline`), and `test-prompts.md` (with verified dataset answers).
2. **[Foundry IQ — Zava Retail Holiday Sales L300 (`foundry-iq/`)](./foundry-iq/README.md)**
   - **Data (`foundry-iq/data/`):** 68-item `catalog/product-catalog.json`, `customerloyalty/customer-loyalty-data.txt` (Joe Platinum **32.40%**), `Zava-Rewards-Program-and-Profiles.md`, and unencrypted `Zava Black Friday Return Policy.docx`.
   - **Agent Scripts (`foundry-iq/agents-build/`):** `00_setup_zava_foundry_prereqs.py` (1-command zero-key Blob + AI Search setup), exact official `agents.py`, `parameters.env.example`, `requirement.txt`, and `run_zava_workflow.py` (guaranteed post-Dec 1, 2026 live workflow runner).
   - **Workflow (`foundry-iq/agents/`):** Exact `FoundryIQ-Workflow.yaml` & `supervisor-agent-instructions.txt`.

---

## References
1. [Microsoft Official TechLab — Building Intelligent Solutions with Microsoft Fabric IQ](https://github.com/microsoft/TechLab-Building-Intelligent-Solutions-with-Microsoft-Fabric-IQ)
2. [Microsoft Official TechLab — Building Intelligent Solutions with Microsoft Foundry IQ](https://github.com/microsoft/TechLab-Building-Intelligent-Solutions-with-Microsoft-Foundry-IQ)
