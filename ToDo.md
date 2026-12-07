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

### Track 1 (Recommended Standard L300) — Zava Retail (`ws-zava-retail-fabric-iq` & `zava-retail-kb`)
- [ ] **Fabric IQ (`ws-zava-retail-fabric-iq`):**
  - [ ] Open `00_generate_zava_retail_data` → attach `Retail_Lakehouse` → **Run all** (creates all 15 Zava Retail Delta tables in `dbo`).
  - [ ] Create Eventhouse `Retail_Eventhouse` → paste Query URI into `01_load_zava_eventhouse_telemetry` → run Cells 1–3 *(keep Cell 4 ready to trigger the live Operations Agent Teams alert!)*.
  - [ ] Open `02_create_zava_retail_ontology` → attach `Retail_Lakehouse` → **Run all** (~10–15 min for `Retail_Ontology` backing Graph to reach **Ready**).
  - [ ] Create & publish `Retail_DataAgent` using [`standard-l300-zava-retail/fabric-iq/data-agent/ai-instructions.md`](./standard-l300-zava-retail/fabric-iq/data-agent/ai-instructions.md) and test prompts from [`test-prompts.md`](./standard-l300-zava-retail/fabric-iq/data-agent/test-prompts.md).
- [ ] **Foundry IQ (`rg-contoso-ai-immersion` / `zava-retail-kb`):**
  - [ ] Index Zava Retail policies & create `zava-retail-kb`:
    ```powershell
    python standard-l300-zava-retail/foundry-iq/src/01_upload_and_index_policies.py
    python standard-l300-zava-retail/foundry-iq/src/02_create_zava_foundry_iq_kb.py
    ```
  - [ ] Verify multi-agent routing & **4/4 PASS** guardrails:
    ```powershell
    python standard-l300-zava-retail/foundry-iq/src/03_run_zava_multi_agent_demo.py
    python standard-l300-zava-retail/foundry-iq/src/04_evaluate_zava_guardrails.py
    ```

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
