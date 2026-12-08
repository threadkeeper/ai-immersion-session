# Stream B — Microsoft Foundry IQ Hands-On Lab

> **Looking for the non-pharma Standard Microsoft L300 Retail track?** See [`standard-l300-zava-retail/foundry-iq/`](../standard-l300-zava-retail/foundry-iq/README.md) (Zava Retail Holiday Sales, Black Friday Return Policy, `Supervisor-Agent` → `Sales-Associate` / `Rewards-Campaign` / `Inventory` workflow).

**Scenario:** *100% Synthetic Contoso Multi-Agent Operations (Cold-Chain + QA + Supply Allocation)*  
**Estimated Time:** 30 min (Live Deep Dive Walkthrough) · 75–90 min (Full Hands-On Build)

In Stream A, **Microsoft Fabric IQ** answered *what is happening right now* in our structured operational data (`SHP-9002` hit `11.4°C`, `BATCH-26-102` is `Quarantined`, Northstar General has a Critical order `ORD-5002`).

In Stream B, **Microsoft Foundry IQ** connects that operational reality to **governed unstructured enterprise knowledge** (Contoso Pharma SOPs, GMP release rules, NRA/ERA reporting timelines, and IT security policies) using **Azure AI Search Agentic Knowledge Bases**, **Microsoft Foundry**, and **Multi-Agent Orchestration**—with zero API keys (Entra ID / Managed Identity only), full citations, and automated guardrails.

---

## 🏗️ Architecture

```mermaid
flowchart TB
    USER["Contoso Pharma Operations / QA Lead<br/>Natural-Language Question"] --> SUP["Supervisor Agent<br/>(Microsoft Foundry · gpt-4.1)"]

    SUP --> SPEC1["Cold-Chain & Logistics Agent<br/>Excursions · Carriers · Hub Capacity"]
    SUP --> SPEC2["GMP Quality & Regulatory Agent<br/>SOP-CC-001 · SOP-QA-014 · SOP-REG-009"]
    SUP --> SPEC3["Supply Allocation Agent<br/>SOP-SC-022 · Tier-1 Hospital SLA"]

    SPEC1 --> FIQ["Foundry IQ Knowledge Base<br/>(Azure AI Search · Agentic Retrieval)"]
    SPEC2 --> FIQ
    SPEC3 --> FIQ

    FIQ --> BLOB["Indexed SOPs (Blob + Vector/Semantic)<br/>5 Contoso Pharma Policy Documents"]
    FIQ --> FAB["Federated Fabric IQ<br/>Ontology / Data Agent"]

    SUP --> GUARD["Guardrails & Evals<br/>Prompt Shields · Groundedness · Citations"]
```

---

## 📋 Lab Modules

| # | Exercise | Description | Estimated Time |
|---|---|---|---|
| **01** | [Foundry Foundation & Models](./labs/01-foundry-foundation.md) | Sign in to Microsoft Foundry (`ai.azure.com`), verify Entra ID auth, inspect `gpt-4.1` and `text-embedding-3-large` deployments | 15 min |
| **02** | [Foundry IQ Knowledge Base](./labs/02-foundry-iq-knowledge-base.md) | Upload & index the 5 Contoso Pharma SOPs into Azure AI Search, create a Foundry IQ Knowledge Base, and connect Fabric IQ | 20 min |
| **03** | [Multi-Agent Orchestration](./labs/03-multi-agent-orchestration.md) | Run the Supervisor + Specialist agents grounded on Foundry IQ & operational context with verifiable citations | 25 min |
| **04** | [Observability, Evals & Guardrails](./labs/04-observability-and-guardrails.md) | Test Prompt Injection shields, run automated Groundedness / Citation evaluations, and inspect traces in Microsoft Foundry | 15 min |

---

## 📂 Assets in This Folder

- **[`agents/contoso-pharma-workflow.yaml`](./agents/contoso-pharma-workflow.yaml)** & **[`agents/supervisor-agent.yaml`](./agents/supervisor-agent.yaml)** — Declarative Microsoft Foundry / Agent Framework workflow & Supervisor Agent YAML definitions (zero-key Entra ID auth, Foundry IQ KB tool, Fabric Data Agent passthrough, guardrails, and OpenTelemetry tracing)
- **[`data/sops/`](./data/sops/)** — 5 original Contoso Pharma SOP documents (`SOP-CC-001`, `SOP-QA-014`, `SOP-SC-022`, `SOP-REG-009`, `SOP-IT-031`)
- **[`src/01_upload_and_index_sops.py`](./src/01_upload_and_index_sops.py)** — Uploads SOPs to Azure Blob Storage, generates embeddings via Microsoft Foundry (`text-embedding-3-large`), and builds the hybrid + semantic Azure AI Search index (Entra ID auth — zero API keys!)
- **[`src/02_create_foundry_iq_kb.py`](./src/02_create_foundry_iq_kb.py)** — Registers a Foundry IQ Knowledge Source + Knowledge Base using Azure AI Search Agentic Retrieval API (with clean graceful fallback if preview API version varies by region)
- **[`src/03_run_multi_agent_demo.py`](./src/03_run_multi_agent_demo.py)** — Runs the full **Supervisor + 3 Specialist Agents** workflow answering executive pharma crisis questions with strict SOP citations
- **[`src/04_evaluate_and_guardrails.py`](./src/04_evaluate_and_guardrails.py)** — Runs a groundedness, citation-accuracy, and prompt-injection safety evaluation suite
- **[`src/05_create_foundry_agents.py`](./src/05_create_foundry_agents.py)** — Creates the **`Pharma-*` Foundry agents** (`Pharma-Supervisor-Agent`, `Pharma-Routing-Classifier-Agent`, `Pharma-Cold-Chain-Agent`, `Pharma-GMP-Regulatory-Agent`, `Pharma-Supply-Allocation-Agent`) with `contoso-pharma-kb` and the Fabric Data Agent as tools
- **[`src/06_run_agent_workflow.py`](./src/06_run_agent_workflow.py)** — Runs the deterministic CLI supervisor routing workflow ([`agents/contoso-pharma-routing-workflow.yaml`](./agents/contoso-pharma-routing-workflow.yaml)) using `Pharma-Routing-Classifier-Agent` when A2A handoffs are enabled
- **[`src/07_enable_pharma_supervisor_handoffs.py`](./src/07_enable_pharma_supervisor_handoffs.py)** — Enables incoming A2A on `Pharma-Cold-Chain-Agent`, `Pharma-GMP-Regulatory-Agent`, and `Pharma-Supply-Allocation-Agent`, creates `pharma-*-a2a` (`UserEntraToken`) connections, and upgrades **`Pharma-Supervisor-Agent`** for single-agent and 2-hop double-barrel Playground delegation
- **[Contoso Pharma Live Demo Walkthrough Guide](../presentations/Microsoft-IQ-Live-Demo-Walkthrough-Guide.pdf)** - Public demo guide; private presenter runbooks kept locally.
- **[`../infra/scripts/05-enable-foundry-tracing.ps1`](../infra/scripts/05-enable-foundry-tracing.ps1)** — Creates Application Insights and connects it to the Foundry project with project managed identity (no keys)
- **[`notebooks/foundry_iq_interactive_lab.ipynb`](./notebooks/foundry_iq_interactive_lab.ipynb)** — Interactive VS Code notebook combining Exercises 01–04 step-by-step

## Focused Handoff Tests

```powershell
python -m unittest discover -s .\stream-b-foundry-iq\src -p test_pharma_supervisor_handoffs.py
```
