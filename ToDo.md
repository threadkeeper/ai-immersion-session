# Facilitator Pre-Flight Checklist — AI Immersion Session & Hackathon

Use this checklist to prepare your hackathon tenant, live demos, GitHub Copilot access, and room logistics before delivering the **Contoso Pharma AI Immersion Session**.

---

## 1. Hackathon Tenant Provisioning & RBAC

- [ ] **Sign in to your Workshop / Hackathon Tenant** as a user with **Subscription Owner** and **User Administrator** (or **Global Administrator** — activate via Entra Privileged Identity Management if your tenant uses PIM):
  ```powershell
  az login --tenant <YOUR_TENANT>.onmicrosoft.com
  ```
- [ ] **Run the Provisioning Scripts (idempotent — safe to re-run):**
  1. Create 10 attendee Entra ID accounts (`hackuser01..hackuser10`) — saves gitignored `attendees-credentials.csv` & `.txt`:
     ```powershell
     .\infra\scripts\01-create-attendee-users.ps1 -UserPrefix hackuser -Count 10
     ```
  2. Deploy shared Azure infrastructure (Microsoft Foundry + `gpt-4.1` & `text-embedding-3-large`, Azure AI Search Standard, Azure Storage, Fabric F8 capacity), grant attendee RBAC, and seed the Foundry IQ SOP index & Knowledge Base:
     ```powershell
     .\infra\scripts\02-deploy-hackathon-infra.ps1 -ResourceGroup rg-pharma-ai-immersion -Location swedencentral
     ```
  3. Provision the Instructor Demo workspace (`ws-pharma-demo-fabric-iq`) + 10 attendee Fabric workspaces (`ws-pharma-01..10-fabric-iq`), upload the 3 Stream A notebooks, and assign Viewer/Admin roles:
     ```powershell
     .\infra\scripts\03-provision-fabric-workspaces.ps1
     ```
- [ ] **Verify Microsoft Fabric Tenant Settings** (`app.fabric.microsoft.com` → Admin Portal → Tenant Settings):
  - [ ] Enable **Copilot and Azure OpenAI Service** (including cross-geo processing if required by region)
  - [ ] Enable **Fabric Data Agent**
  - [ ] Enable **Ontology & Graph (Fabric IQ)** workload
  - [ ] Enable **Operations Agent** (Real-Time Intelligence)

---

## 2. Warm Up Live Demos (At Least 2 Hours Before the Session)

### Stream A — Microsoft Fabric IQ (`ws-pharma-demo-fabric-iq`)
- [ ] Open `00_generate_pharma_data` → attach `Contoso_Pharma_Lakehouse` → click **Run all** (verify all 7 domain tables + `data_verification`).
- [ ] Create Eventhouse `ContosoColdChainEH` → copy its Query URI into `01_load_eventhouse_telemetry` → run Cells 1–3 *(keep Cell 4 ready for the live Operations Agent demo trigger!)*.
- [ ] Open `02_create_pharma_ontology` → attach `Contoso_Pharma_Lakehouse` → click **Run all** and allow ~10–15 minutes for the backing Fabric Graph DB to build to **Ready**.
- [ ] Create & publish `Contoso_SupplyChain_Data_Agent` grounded on `ContosoPharmaSupplyChainOntology` with [`stream-a-fabric-iq/data-agent/ai-instructions.md`](./stream-a-fabric-iq/data-agent/ai-instructions.md).
- [ ] Smoke-test Prompt 1 from [`stream-a-fabric-iq/data-agent/test-prompts.md`](./stream-a-fabric-iq/data-agent/test-prompts.md).
- [ ] Create `Contoso_ColdChain_Ops_Agent` monitoring `ContosoColdChainEH.ColdChainTelemetry` and connect your demo Microsoft Teams channel.

### Stream B — Microsoft Foundry IQ (`rg-pharma-ai-immersion`)
- [ ] Run the multi-agent orchestration demo from VS Code:
  ```powershell
  python stream-b-foundry-iq/src/03_run_multi_agent_demo.py --shipment SHP-9002
  ```
- [ ] Run the guardrails & red-team evaluation suite and verify **4/4 PASS**:
  ```powershell
  python stream-b-foundry-iq/src/04_evaluate_and_guardrails.py
  ```
- [ ] *(Optional)* In [Microsoft Foundry (`ai.azure.com`)](https://ai.azure.com) → **Connected resources**, connect `Contoso_SupplyChain_Data_Agent` so attendees see live Fabric IQ + Foundry IQ federation in the portal UI.

### Stream C — GitHub Copilot (App & VS Code) vs Claude
- [ ] Verify MCP servers start cleanly in VS Code (`.vscode/mcp.json` → `microsoft-learn`, `drawio`, `context7`, `powerpoint`; plus `workiq` if running on an M365-enabled tenant).
- [ ] Verify Stream C Use Case 2 starter web app runs locally (`uvicorn server:app --port 8080` in `stream-c-copilot-vs-claude/use-case-2-fabric-excel-app/app`) and test Entra ID sign-in + OneLake sync to your demo workspace.

---

## 3. GitHub Copilot Licensing (For Follow-Up Azure GenAI Hackathon — February 2027)

- [ ] Generate or verify your **GitHub Golden Ticket** hackathon redemption URL & QR code with enough seats for all attendees ahead of the **Azure GenAI Hackathon (February 2027)**.
- [ ] Pass `--golden-ticket-url` to `presentations/build_deck.py` if you want the private redemption URL kept in local Slide 14 speaker notes, or distribute directly during Hackathon onboarding.
- [ ] Test one redemption link in advance to verify seats are active.

---

## 4. Presentation & Room Readiness

- [ ] Open [`presentations/Contoso-Pharma-AI-Immersion-Frontier-Session.pptx`](./presentations/Contoso-Pharma-AI-Immersion-Frontier-Session.pptx) in PowerPoint, check widescreen 16:9 rendering, and review the embedded **Facilitator Speaker Notes** on Slides 1–14.
- [ ] Prepare attendee handout cards from your local gitignored `attendees-credentials.txt` / `.csv` (never commit credential files or `.env` to Git).
- [ ] Share the `.env` endpoint values securely in the room so Stream B attendees can copy them into their local `.env`.
- [ ] Confirm your Fabric capacity is **Active / Resumed** (not paused) on the morning of the session.
- [ ] Confirm venue Wi-Fi allows access to `github.com`, `app.fabric.microsoft.com`, `ai.azure.com`, and `*.search.windows.net`.

---

## 5. Post-Session Cleanup

- [ ] Pause or delete the Microsoft Fabric capacity immediately after the workshop window closes to avoid ongoing billing.
- [ ] Run the teardown script once attendees finish follow-up labs:
  ```powershell
  .\infra\scripts\04-cleanup-hackathon.ps1 -ResourceGroup rg-pharma-ai-immersion -DeleteFabricWorkspaces -DeleteUsers
  ```
