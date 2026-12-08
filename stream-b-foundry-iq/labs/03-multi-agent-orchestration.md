# Exercise 03: Multi-Agent Orchestration Grounded on Foundry IQ + Fabric IQ

**Estimated Time:** 25 minutes  
**Goal:** Run a governed multi-agent architecture where a **Supervisor Agent** coordinates three specialized agents (**Cold-Chain & Logistics**, **GMP Quality & Regulatory**, and **Supply Allocation**) grounded in both **Foundry IQ** (SOPs) and **Fabric IQ** (operational shipment/batch truth).

---

## Why Multi-Agent + Dual-IQ?

Consider this real-world Harbor City Operations question:
> *"Shipment SHP-9002 hit 11.4°C with sensor confidence 0.42 while carrying ContosoVax-A batch BATCH-26-102 for Northstar General and Harbor Central hospitals. Give us a complete GMP, regulatory, carrier, and emergency hospital-supply action plan."*

No single data silo can answer this safely:
- **Fabric IQ** knows `SHP-9002` → `BATCH-26-102` (`Quarantined`, `91.2%` yield at Harbor City Sterile Hub), carrier `CryoFreight Logistics` (3 excursions in 30 days!), affected Tier-1 hospitals (`ORD-5002`, `ORD-5003`), and alternate `Released` batch `BATCH-26-101` + carrier `Fabrikam Cold Express`.
- **Foundry IQ** knows:
  - `SOP-CC-001`: `11.4°C` + `ConfidenceScore 0.42` = **Level 2 Major Excursion**, mandatory 4-hour quarantine lock, 72-hour stability testing for ContosoVax-A, notify Harbor City QA Duty Officer.
  - `SOP-QA-014`: Yield `91.2%` (`< 95%`) requires mandatory **CAPA**; `Quarantined` batch may **never** ship to hospitals regardless of SLA pressure.
  - `SOP-SC-022`: Dispatch emergency replenishment from `Released` batch via `Fabrikam Cold Express` within 12-hour Tier-1 SLA; place `CryoFreight Logistics` on **immediate contract suspension** (`3 >= 2` excursions in 30 days); flag `HUB-HBC-01` (`86.5% > 85%`) for overflow rerouting.
  - `SOP-REG-009`: Notify Responsible Pharmacist & NRA Inspectorate within **24 hours** (or 72h preventive deviation if intercepted prior to hospital receipt).

---

## Step 1: Run the Multi-Agent Orchestration Script

```powershell
cd stream-b-foundry-iq\src
python 03_run_multi_agent_demo.py
```

Watch the terminal trace as:
1. **Tool Layer** retrieves operational lineage (Fabric IQ snapshot / Data Agent) and queries **Foundry IQ** (`contoso-pharma-sops` / `contoso-pharma-kb`) with hybrid semantic search.
2. **Cold-Chain Specialist** classifies the excursion severity and carrier compliance.
3. **GMP Quality & Regulatory Specialist** enforces `SOP-QA-014` and `SOP-REG-009` NRA/ERA deadlines.
4. **Supply Allocation Specialist** builds the Tier-1 hospital replacement plan under `SOP-SC-022`.
5. **Supervisor Agent** synthesizes a single executive action brief with **explicit SOP & Batch ID citations** and **human QP sign-off gates**!

---

## Step 2: Run the Same Flow on Real Foundry Agents (Routing + Traces)

The script above runs locally. To see the supervisor pick a specialist **inside Microsoft Foundry**:

```powershell
# once: Application Insights connected to the project (Entra / managed identity, no keys)
.\infra\scripts\05-enable-foundry-tracing.ps1

cd stream-b-foundry-iq\src
python 05_create_foundry_agents.py     # creates the 4 agents + 2 project connections
python 06_run_agent_workflow.py        # supervisor routes, specialist answers
```

- `Pharma-Supervisor-Agent` returns **one specialist name**; [contoso-pharma-routing-workflow.yaml](../agents/contoso-pharma-routing-workflow.yaml) shows that routing as a design spec (the in-portal workflow designer retired on Dec 1, 2026, so the script performs the routing).
- Open **Build → Agents** to inspect each agent's instructions and tools, and **Build → Agents → Traces** to see each call. Traces can take a few minutes to appear.

---

## Step 3: Use GitHub Copilot Agent Mode to Extend the Agents!

Now let's put your **GitHub Golden Ticket** to work! In VS Code Copilot Chat (**Agent Mode**), try asking:
> *"In `stream-b-foundry-iq/src/03_run_multi_agent_demo.py`, add a fourth specialist agent called `SecurityGovernanceAgent` grounded on `SOP-IT-031` that verifies every proposed action respects human-in-the-loop approval gates and Entra Agent ID auditing, and run it on the SHP-9009 EastCentral/WestPort scenario."*

---

## ✅ Exercise 03 Checklist
- [ ] Executed `03_run_multi_agent_demo.py` and verified all 4 SOP citations (`SOP-CC-001`, `SOP-QA-014`, `SOP-SC-022`, `SOP-REG-009`)
- [ ] Tested at least one follow-up scenario (e.g., `SHP-9009` East-West Region ERA 48h alert for EastCentral Hospital)
- [ ] Used GitHub Copilot Agent Mode to extend or customize a specialist agent

➡️ **Next:** [Exercise 04: Observability, Guardrails & Evals](./04-observability-and-guardrails.md)
