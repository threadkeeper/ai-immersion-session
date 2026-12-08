# Facilitator Pre-Flight Checklist — AI Immersion Session & Two-Track Demos

Use this checklist to prepare your demo tenant, live demos (**Track 1: Standard Microsoft L300 Zava Retail** and **Track 2: Sanitized Contoso Synthetic Healthcare**), and room logistics before delivering the **AI Immersion Session**.

---

## 1. Demo Tenant Provisioning & RBAC

- [ ] **Sign in to your Workshop / Demo Tenant** as a user with **Subscription Owner** and **Global Administrator** (activate PIM if required):
  ```powershell
  az login --tenant <YOUR_TENANT>.onmicrosoft.com
  ```
- [ ] **Deploy Shared Sanitized Infrastructure (`rg-contoso-ai-immersion`):**
  1. Deploy Microsoft Foundry (`gpt-4.1` & `text-embedding-3-large`), Azure AI Search Standard (Semantic + Entra ID), Azure Storage (Entra ID), and Fabric F8 capacity:
     ```powershell
     .\infra\scripts\02-deploy-hackathon-infra.ps1 -ResourceGroup rg-contoso-ai-immersion -Location swedencentral -ResourcePrefix contoso
     ```
  2. Grant your facilitator admin account permanent scoped roles (avoids repeated PIM prompts during live demos):
     - **Azure Subscription / RG:** `Foundry Owner`, `Foundry Project Manager`, `Foundry User`, `Foundry Project Runtime User`, `Cognitive Services OpenAI Contributor`, `AI Gateway Contributor`, `Search Service Contributor`, `Search Index Data Contributor`, `Storage Blob Data Owner`, `Key Vault Administrator`.
     - **Entra ID (Active):** `Fabric Administrator`, `AI Administrator`, `Power Platform Administrator`, `Security Administrator`, `Compliance Administrator`, `Application Administrator`, `User Administrator`, `Teams Administrator`, `SharePoint Administrator`.
- [ ] **Verify Microsoft Fabric Tenant Settings** (`app.fabric.microsoft.com` → Admin Portal → Tenant Settings):
  - [ ] Enable **Copilot and Azure OpenAI Service** (including cross-geo processing if required by region)
  - [ ] Enable **Fabric Data Agent**
  - [ ] Enable **Ontology & Graph (Fabric IQ)** workload
  - [ ] Enable **Operations Agent** (Real-Time Intelligence)

---

## 2. Warm Up Live Demos (Pick Track 1 or Track 2 — At Least 2 Hours Before Session)

### Track 1 (Recommended Standard L300) — Zava Retail (`ws-zava-retail-fabric-iq` & `foundry-lab-knowledgebase`)
- **Full Step-by-Step Guide:** [`presentations/Microsoft-IQ-Zava-L300-Live-Demo-Walkthrough-Guide.pdf`](./presentations/Microsoft-IQ-Zava-L300-Live-Demo-Walkthrough-Guide.pdf)
- [ ] **Fabric IQ (`ws-zava-retail-fabric-iq`):**
  - [ ] Confirm `Retail_Lakehouse/Files` contains `retail_ontology_package.iq`, `fabriciq_ontology_accelerator-0.1.0-py3-none-any.whl`, and `Zava Black Friday Return Policy.docx` *(already uploaded to `ws-zava-retail-fabric-iq`)*.
  - [ ] Create Eventhouse `Retail_Eventhouse` → copy **Query URI** → paste into Cell 3 of **`Generate Ontology Data`** → **Run all** (loads 15 `dbo.*` Delta tables / 20,983 rows + 3 KQL tables / 29,994 rows).
  - [ ] Paste Query URI into Cell 2 of **`Create Ontology from Package`** → **Run all** (creates **`Retail_Ontology`** with 15 entities & 24 relationships).
  - [ ] Create & publish **`Ontology_DataAgent`** using [`ai-instructions-ontology.md`](./standard-l300-zava-retail/fabric-iq/data-agent/ai-instructions-ontology.md) *(headless check: `python standard-l300-zava-retail/fabric-iq/data-agent/ask_data_agent.py --agent Ontology_DataAgent --all-lab-prompts`)*.
  - [ ] **Manual portal-only:** **`OperationsAgent`** (Generate playbook), `Inventory_Action`, **`Forecast_Activator`** Teams flow using [`operations-agent-config.md`](./standard-l300-zava-retail/fabric-iq/data-agent/operations-agent-config.md), then the KQL `.ingest inline` anomaly rows.
- [ ] **Foundry IQ (`foundry-lab-knowledgebase` & `FoundryIQ-Workflow`):**
  - [ ] Pre-load `customerloyalty` Blob (**Joe Platinum 32.40%**) + **68-item** `product-catalog-index` in one zero-key command *(if Storage is network-locked the Blob step fails; use step below instead)*:
    ```powershell
    python standard-l300-zava-retail/foundry-iq/agents-build/00_setup_zava_foundry_prereqs.py
    ```
  - [ ] Create & publish `Retail_DataAgent` (all 15 `dbo` tables) + grant AI Search identity **Contributor** in Fabric Workspace **Manage access** and **Cognitive Services OpenAI User** on the Foundry account.
  - [ ] Build the KB, connections and agents (portal Ex 3–4 **or** scripted):
    ```powershell
    cd standard-l300-zava-retail/foundry-iq/agents-build
    python ./01_create_foundry_lab_knowledgebase.py
    python ./02_create_foundry_connections.py
    python -m pip install -r ./requirement.txt
    python ./agents.py --include-supervisor
    python ./run_zava_workflow.py
    ```
  - [ ] **Manual portal-only:** `Guardrail11` (Task 6.1) and Evaluations (Task 6.2).

### Track 2 (Sanitized Contoso Synthetic Healthcare) — `ws-contoso-demo-fabric-iq` & `contoso-pharma-kb`
- [ ] **Fabric IQ (`ws-contoso-demo-fabric-iq`):**
  - [ ] Open `00_generate_pharma_data` → attach `Contoso_Pharma_Lakehouse` → **Run all** (all 7 fictional Contoso tables: `ContosoVax-A`, `ContosoOptix`, `ContosoDerma`, `ContosoBioPen`).
  - [ ] Create Eventhouse `ContosoColdChainEH` → copy Query URI into `01_load_eventhouse_telemetry` → run Cells 1–3 *(keep Cell 4 ready for live Operations Agent trigger!)*.
  - [ ] Open `02_create_pharma_ontology` → attach `Contoso_Pharma_Lakehouse` → **Run all** (~10–15 min for Graph DB to reach **Ready**).
  - [ ] Create & publish `Contoso_SupplyChain_Data_Agent` using [`stream-a-fabric-iq/data-agent/ai-instructions.md`](./stream-a-fabric-iq/data-agent/ai-instructions.md) and smoke-test [`test-prompts.md`](./stream-a-fabric-iq/data-agent/test-prompts.md).
- [ ] **Foundry IQ (`rg-contoso-ai-immersion` / `contoso-pharma-kb`):**
  - [ ] Run multi-agent orchestration & **4/4 PASS** guardrails suite:
    ```powershell
    python stream-b-foundry-iq/src/03_run_multi_agent_demo.py --shipment SHP-9002
    python stream-b-foundry-iq/src/04_evaluate_and_guardrails.py
    ```

### Optional — Stream C (GitHub Copilot vs Claude · Follow-Up Hackathon Kit)
- [ ] Verify MCP servers start cleanly in VS Code (`.vscode/mcp.json` → `microsoft-learn`, `drawio`, `context7`, `powerpoint`; plus `workiq` if running on an M365-enabled tenant).
- [ ] Verify Stream C Use Case 2 starter web app runs locally (`uvicorn server:app --port 8080` in `stream-c-copilot-vs-claude/use-case-2-fabric-excel-app/app`).

---

## 3. GitHub Copilot Licensing (For Optional Follow-Up Azure GenAI Hackathon)

- [ ] Generate or verify your **GitHub Golden Ticket** hackathon redemption URL & QR code with enough seats if scheduling a follow-up hands-on hackathon.
- [ ] Pass `--golden-ticket-url` to `presentations/build_deck.py` if you want the private redemption URL stored in local Slide 17 speaker notes (gitignored).

---

## 4. Presentation & Room Readiness

- [ ] Open your local generated deck in PowerPoint, verify widescreen 16:9 rendering, click-to-reveal animations (Slides 3–14), and embedded **Facilitator Speaker Notes** on **Slides 1–17**.
- [ ] Confirm your Fabric capacity is **Active / Resumed** (not paused) on the morning of the session.
- [ ] Confirm venue Wi-Fi allows access to `github.com`, `app.fabric.microsoft.com`, `ai.azure.com`, and `*.search.windows.net`.

---

## 5. Post-Session Cleanup

- [ ] Pause or delete the Microsoft Fabric capacity immediately after the workshop window closes to avoid ongoing billing.
- [ ] Run the teardown script once follow-up sessions conclude:
  ```powershell
  .\infra\scripts\04-cleanup-hackathon.ps1 -ResourceGroup rg-contoso-ai-immersion -DeleteFabricWorkspaces -DeleteUsers
  ```
