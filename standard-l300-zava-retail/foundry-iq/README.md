# Standard L300 Foundry IQ Lab — Zava Retail (Holiday Sales)

- **Step-by-Step PDF Guide:** **[`Microsoft-IQ-Zava-L300-Live-Demo-Walkthrough-Guide.pdf`](../../presentations/Microsoft-IQ-Zava-L300-Live-Demo-Walkthrough-Guide.pdf)** *(Pages 2 & 9–14)*.
- **Scenario:** **Zava Retail Holiday Sales** — uniting **Microsoft Fabric IQ** (`Retail_Lakehouse` + `Retail_DataAgent`) with **Microsoft Foundry IQ** (**3-source** `foundry-lab-knowledgebase`: Blob Storage + AI Search + OneLake) and a **Supervisor + 3 Specialist Multi-Agent Workflow** [1].
- **Architecture Principle (Miguel, AI Architect):** *"The agent shouldn't know everything — it should know who to ask."*
- **Zero-Key Security:** Works seamlessly on **Microsoft Entra ID** (`disableLocalAuth: true`) tenants — zero static API keys required.

---

## 6-Exercise Official L300 Flow

| Exercise | Exact Files in Repo | What You Build & Verify |
|---|---|---|
| **Pre-Flight (30s)** | [`agents-build/00_setup_zava_foundry_prereqs.py`](./agents-build/00_setup_zava_foundry_prereqs.py)<br>[`data/catalog/product-catalog.json`](./data/catalog/product-catalog.json)<br>[`data/customerloyalty/customer-loyalty-data.txt`](./data/customerloyalty/customer-loyalty-data.txt) | 1-command zero-key setup replacing Skillable backend: populates Blob container **`customerloyalty`** (**Joe Platinum 32.40%**) & AI Search **`product-catalog-index`** (**68 Zava items**) |
| **Ex 1 · Fabric Foundation & RBAC** | [`../fabric-iq/notebooks/Generate Lakehouse Data.ipynb`](../fabric-iq/notebooks/Generate%20Lakehouse%20Data.ipynb)<br>[`../fabric-iq/data-agent/ai-instructions-lakehouse.md`](../fabric-iq/data-agent/ai-instructions-lakehouse.md) | Reuse `Retail_Lakehouse` (15 `dbo` tables + unencrypted `Zava Black Friday Return Policy.docx`), create & publish **`Retail_DataAgent`**, and grant AI Search identity **Contributor/Admin** in Fabric Workspace **Manage access** |
| **Ex 2 · Foundry Foundation** | Microsoft Foundry (`ai.azure.com`) | Confirm **New Foundry** toggle ON; verify/deploy Chat (`gpt-4o` or `gpt-4.1`) + Embedding (`text-embedding-ada-002` or `text-embedding-3-large`) models |
| **Ex 3 · Foundry IQ Knowledge Base** | Foundry Portal (`Build → Knowledge`) | Create **`foundry-lab-knowledgebase`** uniting **`customer-loyalty-data`** (Blob), **`product-catalog`** (AI Search index), and **`return-policy`** (Microsoft OneLake → `Retail_Lakehouse`) |
| **Ex 4 · Intelligent Agents** | [`agents/supervisor-agent-instructions.txt`](./agents/supervisor-agent-instructions.txt)<br>[`agents-build/agents.py`](./agents-build/agents.py)<br>[`agents-build/parameters.env.example`](./agents-build/parameters.env.example)<br>[`agents-build/requirement.txt`](./agents-build/requirement.txt) | Connect **Fabric IQ** / **Fabric Data Agent** tool, create **`Supervisor-Agent`** in portal, fill `parameters.env`, and run `python ./agents.py` to create **`Rewards-Campaign-Agent`**, **`Sales-Associate-Agent`**, and **`Inventory-Agent`** |
| **Ex 5 · Multi-Agent Workflow & Trace** | [`agents/FoundryIQ-Workflow.yaml`](./agents/FoundryIQ-Workflow.yaml)<br>[`agents-build/run_zava_workflow.py`](./agents-build/run_zava_workflow.py) | Paste exact YAML in Foundry Workflows **OR** run `python ./run_zava_workflow.py` *(post-Dec 1, 2026 live runner)* across all **4 official Task 5.3 validation prompts** + inspect **Build → Traces** |
| **Ex 6 · Guardrails & Evaluations** | Foundry Portal + [`src/04_evaluate_zava_guardrails.py`](./src/04_evaluate_zava_guardrails.py) | Create **`Guardrail11`** (**Jailbreak**, **Content Safety**, **Protected Materials**) on all 4 agents + run **Evaluations** (10 synthetic rows on `Supervisor-Agent`) + optional CLI red-team check |

---

## Run Locally (Exact L300 Commands — Zero API Keys)

```powershell
# 0. Pre-load customerloyalty Blob (Joe 32.40%) + 68-item product-catalog-index
az login
python standard-l300-zava-retail/foundry-iq/agents-build/00_setup_zava_foundry_prereqs.py

# 0b. Optional code-first KB (3 sources + foundry-lab-knowledgebase). Use when Storage is network-locked:
#     loyalty files go to OneLake Files/customerloyalty instead of Blob.
python standard-l300-zava-retail/foundry-iq/agents-build/01_create_foundry_lab_knowledgebase.py

# 1. Create connections (KB MCP + Fabric IQ) and write parameters.env automatically
#    (or do Ex 3 & 4.1-4.2 in the portal and fill parameters.env by hand):
cd standard-l300-zava-retail/foundry-iq/agents-build
python ./02_create_foundry_connections.py
python -m pip install -r ./requirement.txt
python ./agents.py --include-supervisor

# 2. Execute all 4 official Lab 2 validation prompts against your REAL Foundry agents (+ inspect Build -> Traces):
python ./run_zava_workflow.py

# 3. Optional CLI bonus red-team & guardrails eval suite:
python ../src/01_upload_and_index_policies.py
python ../src/04_evaluate_zava_guardrails.py
```

---

## Presenter flow: real handoffs in the Playground

- **Public walkthrough:** [Zava L300 Live Demo Walkthrough Guide](../../presentations/Microsoft-IQ-Zava-L300-Live-Demo-Walkthrough-Guide.pdf); private presenter runbooks kept locally.
- **Why the original supervisor only names an agent:** the lab instructions define a **classifier**, without delegation tools; the YAML/CLI caller performs the second invocation.
- **Enable real server-side delegation after creating the `Retail-*` agents:**
  ```powershell
  python .\standard-l300-zava-retail\foundry-iq\agents-build\03_enable_supervisor_handoffs.py
  ```
- **Changes:** authenticated incoming A2A on **`Retail-Sales-Associate-Agent`**, **`Retail-Rewards-Campaign-Agent`**, and **`Retail-Inventory-Agent`**; **`retail-sales-a2a`**, **`retail-rewards-a2a`**, **`retail-inventory-a2a`** connections; a new **`Retail-Supervisor-Agent`** version supporting both single-specialist routing and multi-agent double-barrel chaining (aligned with 10 Lakehouse-backed paints in `product-catalog-index`).
- **Access behavior:** existing **Entra** endpoint schemes retained; **UserEntraToken** compatibility connections preserve the signed-in user for downstream Fabric access; no new RBAC grants or anonymous endpoints [3][4].
- **Preserved flow:** original classifier under **`Retail-Routing-Classifier-Agent`**; CLI automatically uses it when the supervisor has A2A tools; saved YAML points at the classifier. Re-running **`agents.py --include-supervisor`** preserves configured supervisor A2A tools.
- **Portal check:** refresh -> latest **Version** -> **New chat**; expect a full specialist answer (or chained Sales + Warehouse inventory table for double-barrel prompts), not an agent-name string. Service trace labels may still say **a2a_preview_call** despite an **a2a v1.0** tool definition.
- **Focused tests:**
  ```powershell
  python -m unittest discover -s .\standard-l300-zava-retail\foundry-iq\agents-build -p test_supervisor_handoffs.py
  ```

---

## References
1. [Microsoft Official TechLab — Building Intelligent Solutions with Microsoft Foundry IQ](https://github.com/microsoft/TechLab-Building-Intelligent-Solutions-with-Microsoft-Foundry-IQ)
2. [Microsoft Learn — Foundry IQ & Agentic Retrieval Overview](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq)
3. [Microsoft Learn - Connect an A2A agent tool](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/agent-to-agent)
4. [Microsoft Learn - Enable incoming A2A with authenticated endpoint access](https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/enable-agent-to-agent-endpoint)
