# Exercise 04: Create & Ground a Fabric Data Agent on Your Ontology

**Estimated Time:** 15 minutes  
**Goal:** Turn `ContosoPharmaSupplyChainOntology` into a governed natural-language **Fabric Data Agent** that executives, supply-chain planners, and downstream **Microsoft Foundry** agents can query with zero SQL or GQL required.

---

## Step 1: Create the Fabric Data Agent

1. In your workspace (`ws-pharma-<NN>-fabric-iq`), click **+ New item** → search for and select **Fabric data agent** (under Fabric IQ / Data Science).
2. Name it: **`Contoso_SupplyChain_Data_Agent`** and click **Create**.
3. When prompted to select data sources, select **OneLake data hub** → choose **`ContosoPharmaSupplyChainOntology`** → click **Add**.
   - *(Tip: You can also attach `Contoso_Pharma_Lakehouse` if you want to compare Lakehouse-only vs Ontology-grounded reasoning!)*

---

## Step 2: Add Curated AI Instructions

1. In the left configuration pane of your Data Agent, open **AI instructions** (Agent instructions).
2. Open [`data-agent/ai-instructions.md`](../data-agent/ai-instructions.md) in VS Code, copy the instruction block, and paste it into the **AI instructions** box.
3. Click **Save / Apply**.

Why do AI Instructions matter?
- They encode **Contoso Pharma-specific semantics** (e.g., `excursionFlag = 'YES'` or `maxRecordedTempC > maxTempC`, mandatory QA hold warnings for `Quarantined` / `UnderInvestigation` batches, and strict anti-hallucination rules).

---

## Step 3: Validate with Natural-Language Prompts

Open [`data-agent/test-prompts.md`](../data-agent/test-prompts.md) and test Prompts 1 through 5 in the Data Agent chat panel:

1. **Blast Radius (multi-table join):**
   > *"Which Tier-1 hospitals have Critical or High priority orders affected by cold-chain temperature excursions? For each affected order, show the hospital, product, peak recorded temperature vs allowed max temperature, batch QA status, and manufacturing site."*
2. **Inspect the Reasoning Trace:** Expand the **Steps** in the Data Agent response to see the generated query. With an ontology as context, the agent writes a **source-native** query (**SQL** against the lakehouse, **KQL** for the Eventhouse). It does **not** run GQL unless you add the Graph model as a separate source. Check that the joins and filters match the question.
3. **Run the Bridge Prompt (Prompt 5):**
   > *"Shipment SHP-9002 reached 11.4°C for a cold-chain immunology vaccine batch. According to Contoso Pharma SOP-CC-001, what is the mandatory quarantine window and NRA notification requirement?"*
   - Notice the boundary: **Fabric IQ** owns your structured operational truth, while **Foundry IQ** (Stream B) owns unstructured SOPs & regulatory documents and federates with Fabric IQ!

---

## Step 4: Publish for Foundry IQ Federation

1. Click **Publish** in the top-right corner of **`Contoso_SupplyChain_Data_Agent`**.
2. Add a publish description: `Contoso Pharma Cold-Chain Ontology Data Agent v1`.
3. Copy the published **Data Agent endpoint / item ID**—you can connect it directly inside **Stream B (Microsoft Foundry IQ)** as a Fabric tool!

---

## ✅ Exercise 04 Checklist
- [ ] Created `Contoso_SupplyChain_Data_Agent` grounded on `ContosoPharmaSupplyChainOntology`
- [ ] Applied curated AI Instructions from `ai-instructions.md`
- [ ] Verified Prompts 1–5 and inspected the transparent query trace
- [ ] Published the Data Agent for downstream Foundry integration

➡️ **Next:** [Exercise 05: Real-Time Operations Agent & Automated Alerts](./05-operations-agent.md)
