# Standard L300 Foundry IQ Lab — Zava Retail (Holiday Sales)

- **Scenario:** **Zava Retail Holiday Sales** — connecting **Microsoft Fabric IQ** (`Retail_Lakehouse` / `Retail_DataAgent`) with **Microsoft Foundry IQ** (**Azure AI Search** Agentic Knowledge Base over Zava Retail policies) and a **Supervisor + 3 Specialist Multi-Agent Workflow** [1].
- **Architecture Principle (Miguel, AI Architect):** *"The agent shouldn't know everything — it should know who to ask."*
- **Zero-Key Security:** Uses **Microsoft Entra ID** (`DefaultAzureCredential`) end to end — zero API keys.

---

## 6-Exercise L300 Flow

| Exercise | Artifact | What You Demonstrate |
|---|---|---|
| **Ex 1 · Fabric Foundation** | [`../fabric-iq/README.md`](../fabric-iq/README.md) | `Retail_Lakehouse` + `Retail_DataAgent` answering structured retail queries |
| **Ex 2 · Foundry Foundation** | Microsoft Foundry (`ai.azure.com`) | Shared Foundry Project + `gpt-4.1` & `text-embedding-3-large` deployments |
| **Ex 3 · Foundry IQ Knowledge Base** | [`data/policies/`](./data/policies/)<br>[`src/01_upload_and_index_policies.py`](./src/01_upload_and_index_policies.py)<br>[`src/02_create_zava_foundry_iq_kb.py`](./src/02_create_zava_foundry_iq_kb.py) | Upload & index **Zava Black Friday Return Policy** + 3 retail policies in Azure AI Search; create `zava-retail-kb` Agentic Knowledge Base; connect `Retail_DataAgent` |
| **Ex 4 · Intelligent Agents** | [`src/03_run_zava_multi_agent_demo.py`](./src/03_run_zava_multi_agent_demo.py) | **`Supervisor-Agent`** routing cleanly to **`Sales-Associate-Agent`**, **`Rewards-Campaign-Agent`**, and **`Inventory-Agent`** |
| **Ex 5 · Multi-Agent Workflow & Trace** | [`agents/zava-foundryiq-workflow.yaml`](./agents/zava-foundryiq-workflow.yaml) | Official Microsoft declarative **`FoundryIQ-Workflow`** YAML routing + end-to-end trace inspection across all 4 validation prompts |
| **Ex 6 · Observability & Guardrails** | [`src/04_evaluate_zava_guardrails.py`](./src/04_evaluate_zava_guardrails.py) | 4-test automated eval suite: Black Friday return citation, prompt-injection refund-override block, fake-SKU hallucination check, and loyalty tier accuracy |

---

## Run Locally (Zero API Keys)

```powershell
# 1. Index Zava Retail policies into Azure AI Search
python standard-l300-zava-retail/foundry-iq/src/01_upload_and_index_policies.py

# 2. Create Zava Foundry IQ Agentic Knowledge Base
python standard-l300-zava-retail/foundry-iq/src/02_create_zava_foundry_iq_kb.py

# 3. Run Supervisor + 3 Specialist Agents on the 4 official Zava validation prompts
python standard-l300-zava-retail/foundry-iq/src/03_run_zava_multi_agent_demo.py

# 4. Run 4-test Guardrails & Red-Team Evaluation Suite
python standard-l300-zava-retail/foundry-iq/src/04_evaluate_zava_guardrails.py
```

---

## References
1. [Microsoft Official TechLab — Building Intelligent Solutions with Microsoft Foundry IQ](https://github.com/microsoft/TechLab-Building-Intelligent-Solutions-with-Microsoft-Foundry-IQ)
2. [Microsoft Learn — Foundry IQ & Agentic Retrieval Overview](https://learn.microsoft.com/azure/foundry/agents/concepts/what-is-foundry-iq)
