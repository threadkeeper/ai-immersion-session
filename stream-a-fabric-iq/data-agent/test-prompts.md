# Fabric Data Agent — Verified Live Demo & Attendee Test Prompts

Use these prompts during **Part B.1 (Live Deep Dive)** and **Exercise 4** to test your Fabric Data Agent grounded on `ContosoPharmaSupplyChainOntology`.

---

## Prompt 1 — Executive Blast Radius (The Showstopper)
> **Prompt:**  
> *"Which Tier-1 hospitals have Critical or High priority orders affected by cold-chain temperature excursions? For each affected order, show the hospital, product, peak recorded temperature vs allowed max temperature, batch QA status, and manufacturing site."*

**What to point out live:**
- The ontology gives the agent **context** (entities, relationships, bindings). The agent then writes a **source-native query**, normally **SQL** against the lakehouse tables, joining `HospitalCustomer ← CustomerOrder → Shipment ← ProductionBatch → Product` + `ManufacturingSite`. Expand **Steps** to show it.
- It surfaces exact excursions (e.g., `SHP-9002`, `SHP-9005`, `SHP-9009`) affecting Tier-1 hospitals such as **Northstar General Hospital** and **Harbor Central Medical Center**, together with peak temperatures (`11.4°C`, `12.8°C`, `10.2°C`) vs the `8.0°C` sterile cold-chain ceiling!

---

## Prompt 2 — Plant Quality & Yield Analysis
> **Prompt:**  
> *"Compare batch yield percentages and QA statuses across our Domestic Region manufacturing sites (Harbor City and Bayview). Which batches are currently Quarantined or UnderInvestigation?"*

**What to point out live:**
- Grounds cleanly in `ManufacturingSite` and `ProductionBatch` without confusing Harbor City Sterile Hub (`SITE-HBC-01`) with Harbor City Logistics Hub (`HUB-HBC-01`) because the Ontology defines them as distinct entity types!

---

## Prompt 3 — Carrier Performance & Cold-Chain Risk
> **Prompt:**  
> *"Which logistics carriers have had cold-chain excursions, how many shipments did each carrier handle, and which distribution hubs were those shipments routed through?"*

**What to point out live:**
- Highlights carrier reliability differences (e.g., `CryoFreight Logistics` vs `Fabrikam Cold Express`) and connects shipments to hubs (`Harbor City Logistics Hub`, `Metro Central Cold-Chain DC`, `WestPort Cold Gateway`).

---

## Prompt 4 — Hub Capacity Pressure Check
> **Prompt:**  
> *"Which distribution hubs are above 80% cold-storage utilization, and how many active shipments are currently routing through them?"*

**What to point out live:**
- Bridges operational capacity (`DistributionHub.currentUtilizationPct`) with live shipment flow to inform reallocation before a cold-chain bottleneck occurs.

---

## Prompt 5 — Bridge Question to Stream B (Foundry IQ!)
> **Prompt:**  
> *"Shipment SHP-9002 reached 11.4°C for a cold-chain immunology vaccine batch. According to Contoso Pharma SOP-CC-001, what is the mandatory quarantine window and NRA notification requirement?"*

**Expected behaviour (and why it's the perfect segue to Stream B!):**
- Fabric IQ knows the **structured operational facts** about `SHP-9002`, its batch, and affected hospitals—but it does **not** store unstructured regulatory SOP PDFs/Markdown policies!
- That's the exact handoff to **Stream B: Microsoft Foundry IQ**, where **Foundry IQ** indexes `SOP-CC-001` and `SOP-REG-009` and federates with **Fabric IQ** to produce a single governed answer!
