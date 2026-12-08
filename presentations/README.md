# Presentations — Contoso Pharma AI Immersion Session

This folder contains the reproducible Python generator for the **17-slide corporate Microsoft-style interactive deck** (`10:00 – 15:00` full immersion schedule for IT / Group Tech decision-makers, covering 5 live tech demos + 3-page Commercial, Licensing & FY27 Cost Levers One-Sheets) plus the L300 Fabric IQ & Foundry IQ live demo walkthrough guides.

## Design Highlights

- **Modern Microsoft Azure Editorial Theme:** Crisp white canvas, `#0F172A` navy ink, `#0078D4` Azure Blue, `#F5F7FA` subtle surfaces, flat hairline borders (zero drop shadows), Segoe UI.
- **Problem-First Click-to-Reveal:** Every discussion slide opens with **only the real-world IT leadership challenge and plain-English scenario question** (zero product spoilers). Click **Next** once to reveal the Microsoft Solution banner, 4 practical bullets, and a uniform hand-drawn editorial ink-trace illustration.
- **CIO & Group Tech Gatekeeper Focus:** Centers on Cost Management, Governance, Flexibility & Security — including **2 spaced-out Azure SRE Agent scenarios** (Kubernetes outage to exact code line + silent $20/day Log Analytics TTL drift) and a **3-page Commercial, Licensing & FY27 Cost Levers Reference** (AI Flex Plan vs. UBB, License Tiers & Indicative Pricing, and FY27 Enterprise Cost Levers & Cutoff Dates).

## Walkthrough Guides (PDFs — Fabric IQ & Foundry IQ L300 Flow)

- **Private presenter runbooks and their dedicated builders:** local-only; excluded from the public repository.
- **[`Microsoft-IQ-Zava-L300-Live-Demo-Walkthrough-Guide.pdf`](./Microsoft-IQ-Zava-L300-Live-Demo-Walkthrough-Guide.pdf)** *(Public · 14 landscape 16:9 pages · **Exact Official Microsoft L300 Zava Retail Edition**)* — Complete, step-by-step walkthrough following both official Microsoft L300 Zava TechLabs verbatim (**Fabric IQ Lab 1 Ex 01–05** + **Foundry IQ Lab 2 Ex 1–6**) with the exact **50,977-row** `retail_ontology_package.iq`, `fabriciq_ontology_accelerator-0.1.0-py3-none-any.whl`, exact notebooks, **68-item** Product Catalog, **Joe Platinum (32.40%)** Loyalty, unencrypted Black Friday Return Policy, `agents.py`, `FoundryIQ-Workflow.yaml`, `run_zava_workflow.py`, and Dec-2026 zero-key/portal safeguards. Generated via [`build_zava_l300_walkthrough_pdf.py`](./build_zava_l300_walkthrough_pdf.py):
  ```powershell
  python presentations/build_zava_l300_walkthrough_pdf.py
  ```
- **[`Microsoft-IQ-Live-Demo-Walkthrough-Guide.pdf`](./Microsoft-IQ-Live-Demo-Walkthrough-Guide.pdf)** *(Public · 12 landscape 16:9 pages · Contoso Pharma Edition)* — Screen-by-screen click guide for both **Fabric IQ** and **Foundry IQ** tailored to the synthetic Contoso Pharma cold-chain scenario (`stream-a-fabric-iq/` + `stream-b-foundry-iq/`), with clickable numbered references (`[1]`–`[10]`).
- **`INTERNAL-Facilitator-Demo-Runbook.pdf`** *(Gitignored · 13 pages)* — Facilitator-only edition adding a live Session Launchpad page with tenant sign-in accounts, direct Azure/Fabric/Foundry portal links, Eventhouse Query URI, and copy-paste terminal commands. Generated locally via [`build_walkthrough_pdfs.py`](./build_walkthrough_pdfs.py):
  ```powershell
  # Regenerate public PDF:
  uv run python presentations/build_walkthrough_pdfs.py --mode public

  # Regenerate local gitignored internal facilitator PDF (reads live endpoints from local .env):
  uv run --with python-dotenv python presentations/build_walkthrough_pdfs.py --mode internal --tenant-domain <TENANT> --admin-upn <UPN> --demo-ws-id <WS_ID> --fabric-capacity <CAP_NAME> --eventhouse-uri <KUSTO_URI>
  ```

---

## Files (Interactive Slide Deck)

- **[`build_deck.py`](./build_deck.py)** — Reproducible `python-pptx` generator with OOXML click-to-reveal animations, fitted editorial ink-trace visuals, and embedded **Facilitator Speaker Notes** on every slide.
- **`Contoso-Pharma-AI-Immersion-Frontier-Session.pptx`** & **`assets/`** *(both gitignored)* — Generated locally so facilitators can safely embed speaker names and local editorial visuals without exposing private info in the public repository.

### Generate Locally

```powershell
# Clean generic deck
python presentations/build_deck.py

# Facilitator deck with speaker names (stays local & gitignored!)
python presentations/build_deck.py `
  --opening-partner "Opening Partner" `
  --lead-speaker "Lead Name" `
  --security-speaker "Security Lead" `
  --copilot-speaker "Copilot Lead" `
  --co-speaker "Co-Lead Name"
```

---

## Deck Blueprint (17 Slides · 10:00 – 15:00)

| Slide | Section | Topic | Click-to-Reveal? |
|---|---|---|---|
| **01** | Title | From "Break or Breach" to the Frontier Enterprise | No |
| **02** | Schedule | 10:00–15:00 Agenda (60m Opening · 30m Break · Agent 365 Control Plane & Perception · Fabric IQ · 60m Lunch · AI Flex Plan & Agent 365 FinOps · Threadlight & Citadel · Foundry IQ) | No |
| **03** | Challenge | Defending at Machine Speed: The "Break or Breach" Dilemma | Yes (Challenge → Threat Reality + Sketch) |
| **04** | Challenge | Resolving Complex Cloud & Kubernetes Outages Faster | Yes (Challenge → Azure SRE Agent + Sketch) |
| **05** | Challenge | Preventing Data Oversharing Across Workplace AI | Yes (Challenge → Work IQ & Purview + Sketch) |
| **06** | Challenge | Unifying Operational Truth Across Siloed Enterprise Systems | Yes (Challenge → Fabric IQ & Ontology + Sketch) |
| **07** | Challenge | Enforcing Safety & Audit Checks Before Deploying AI on SOPs | Yes (Challenge → Foundry IQ & AI Search + Sketch) |
| **08** | Challenge | Blending Live External Web Info Without Data Leaks | Yes (Challenge → Web IQ via MCP + Sketch) |
| **09** | Challenge | Governing Autonomous Agents Like Digital Employees | Yes (Challenge → Copilot Autopilot & Entra ID + Sketch) |
| **10** | Challenge | Setting Hard AI Spend Caps, Flexible Budgets & Proving ROI | Yes (Challenge → AI Flex & Agent 365 FinOps + Sketch) |
| **11** | Challenge | Detecting & Stopping Silent Cloud Bill Creep | Yes (Challenge → Azure Cost % Alerts & SRE Agent + Sketch) |
| **12** | Challenge | Controlling Multi-Vendor Agent Sprawl & Scaling SOC Output | Yes (Challenge → Agent 365 & Perception + Sketch) |
| **13** | Challenge | Consolidating Multi-Model AI Demand & Cutting Spend | Yes (Challenge → GitHub Copilot Fusion + Sketch) |
| **14** | Challenge | Managing Individual Project Token Budgets and Throttling | Yes (Challenge → Threadlight & Citadel + Sketch) |
| **15** | One-Sheet (1/3) | **Commercial Model** — Covered by AI Flex Plan (MCA-E) vs. UBB (PAYG), F-SKU & Fixed USL | No |
| **16** | One-Sheet (2/3) | **Licensing Tiers & Indicative Pricing** — E5/E7, Agent 365, Perception, Studio, Foundry/Threadlight, Citadel, SRE & GitHub | No |
| **17** | One-Sheet (3/3) | **FY27 Enterprise Cost Levers, Funded Delivery & Key Cutoff Dates** — MACC/ACD, E7, FastTrack, Vouchers, Guardrails & Dec 2026–Jun 2027 Timeline | No |

---

## Public Sources & References

All product facts and architecture content are grounded exclusively in publicly available **Microsoft Learn**, **Microsoft Official Blog**, **Microsoft Security Blog**, **Microsoft Ignite 2026**, **GitHub Blog**, and public industry commentary. See [`../ToDo.md`](../ToDo.md) for pre-session facilitator readiness steps.
