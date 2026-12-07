# Exercise 02: Build the Foundry IQ Knowledge Base (SOPs + Fabric Federation)

**Estimated Time:** 20 minutes  
**Goal:** Upload the 5 Contoso Pharma SOP documents to Azure Blob Storage, index them with hybrid vector + semantic search in Azure AI Search, register a **Foundry IQ Knowledge Base**, and link your **Fabric IQ Data Agent** from Stream A.

---

## Step 1: Review the Unstructured Contoso Pharma SOP Documents

Inspect the 5 synthetic policy documents in `stream-b-foundry-iq/data/sops/`:
1. `SOP-CC-001` — Cold-Chain Excursion thresholds (`2–8°C`, Level 2 `>10°C` = 4-hour quarantine lock + 72-hour stability testing for ContosoVax-A; `>=12°C` biologic escalation for ContosoBioPen; `ConfidenceScore < 0.70` = presumed Level 2 excursion)
2. `SOP-QA-014` — Sterile Batch Release gate (never ship `Quarantined`/`UnderInvestigation`, mandatory CAPA if yield `< 95%`)
3. `SOP-SC-022` — Tier-1 Hospital 12–24h SLA reallocation, `> 85%` hub overflow rerouting, carrier probation at `>= 2` excursions in 30 days
4. `SOP-REG-009` — NRA 24h / 72h reporting and ERA 48h rapid alert rules + 7-year audit log retention
5. `SOP-IT-031` — Enterprise AI Agent Governance & "Break or Breach" security standard

---

## Step 2: Upload & Index SOPs into Azure AI Search

Run Script 1 (uses Entra ID RBAC — no keys!):

```powershell
cd stream-b-foundry-iq\src
python 01_upload_and_index_sops.py
```

> **Facilitator Note for Shared Hackathon Runs:** The facilitator has already run this once to seed the shared `contoso-pharma-sops` index! Attendees can either query the shared index directly OR pass `--index-name contoso-sops-hackuser<NN>` to create their own personal index!

Example for personal attendee index:
```powershell
python 01_upload_and_index_sops.py --index-name contoso-sops-hackuser01
```

---

## Step 3: Create the Foundry IQ Knowledge Base

Run Script 2 to register the **Knowledge Source** and **Foundry IQ Knowledge Base** (`contoso-pharma-kb`) on Azure AI Search:

```powershell
python 02_create_foundry_iq_kb.py
```

### Portal Verification (Microsoft Foundry → Knowledge)
1. Open [https://ai.azure.com](https://ai.azure.com) → your Foundry Project → select **Knowledge** in the left navigation.
2. Select the shared Azure AI Search service (`srch-pharma-...`).
3. Confirm **`contoso-pharma-kb`** (and the underlying `contoso-pharma-sops` index) is listed and searchable.

---

## Step 4: Connect Fabric IQ (Stream A) to Foundry

To give your Foundry agents **both** structured operational facts (Fabric IQ) and unstructured policy truth (Foundry IQ):

1. In Microsoft Foundry (`ai.azure.com`), open your Project → **Connected resources** (or **Agents → Add Tool → Microsoft Fabric**).
2. Add a **Microsoft Fabric** connection pointing to your published **`Contoso_SupplyChain_Data_Agent`** from Stream A (or the instructor's reference agent in `ws-pharma-demo-fabric-iq`).
3. Notice how **identity passthrough** enforces OneLake / Fabric workspace RBAC automatically—an agent can only see the operational data the signed-in user is authorized to view!

---

## ✅ Exercise 02 Checklist
- [ ] Indexed all 5 Contoso Pharma SOPs with vector + semantic configuration
- [ ] Created/verified the Foundry IQ Knowledge Base (`contoso-pharma-kb`)
- [ ] Connected Microsoft Fabric Data Agent to the Foundry project

➡️ **Next:** [Exercise 03: Multi-Agent Orchestration (Supervisor + Specialists)](./03-multi-agent-orchestration.md)
