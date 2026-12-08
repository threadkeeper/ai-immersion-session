# Contoso Pharma IT — AI Immersion Session & Hands-On Hackathon

> **Interactive Executive Conversation & Technical Deep Dive**  
> **Format:** 5-Hour Live Immersion (10:00 – 15:00 · Challenge-First Frontier Dialogue · 5 Live Tech Demos · 3-Page FY27 Commercial Reference) + Two Side-by-Side Synthetic Demo Tracks

Welcome to the **AI Immersion Session** repository. This repository contains everything needed for the interactive IT leadership discussion and live technical demos across **Microsoft Fabric IQ** and **Microsoft Foundry IQ**, with **two side-by-side synthetic demo tracks** (**Standard Microsoft L300 Zava Retail** and **Sanitized Contoso Synthetic Healthcare**).

---

## 🎯 Session Philosophy: Zero Passive Slides

The measure of success for this session is **not** how many slides we click through—it is how many tough questions we debate as a leadership and engineering team.

Every topic in **Part A** opens with a **provocative question** (several with no single right answer) grounded in what is happening *right now*:
- **CrowdStrike CEO George Kurtz's "Break or Breach" reality** (Nov 2026): AI-driven vulnerability discovery drove a 300% surge in CVEs and collapsed traditional 30-day patch windows into hours.
- **Microsoft's Frontier Architecture**: How the four **Microsoft IQ** layers (`Work IQ`, `Fabric IQ`, `Foundry IQ`, `Web IQ`) combine with **Autopilot**, **Agent 365 Business Analytics**, **Project Perception**, **GitHub Copilot Fusion & Review Agent**, **Azure SRE Agent**, and **Threadlight / Agentic Loop**.

---

## 🗓️ Agenda (Full Immersion Day · 10:00 – 15:00)

| Time | Duration | Block | Focus | Materials |
|---|---|---|---|---|
| `10:00 – 11:00` | `60 min` | **Part 1 · Opening & Frontier Conversation** | Break or Breach · 4 Microsoft IQs · 6 Frontier Technologies *(discussion-first, click-to-reveal)* | [Presentations](./presentations/README.md) |
| `11:00 – 11:30` | `30 min` | **Morning Break** | Refreshments & Networking | — |
| `11:30 – 12:00` | `30 min` | **Session A · Agent 365 Control Plane & Project Perception** | Multi-vendor agent sprawl control, Defender/Sentinel SOC output & Guardian Agents | [Presentations](./presentations/README.md) |
| `12:00 – 12:30` | `30 min` | **Session B · Microsoft Fabric IQ Deep Dive** | Workspace, Lakehouse, Eventhouse, Ontology, Graph GQL, Data & Operations Agents | [Zava Retail L300](./standard-l300-zava-retail/fabric-iq/README.md) · [Contoso Stream A](./stream-a-fabric-iq/README.md) |
| `12:30 – 13:30` | `60 min` | **Lunch Break** | Networking & Q&A | — |
| `13:30 – 14:00` | `30 min` | **Session C · AI Flex Plan, Agent 365 FinOps & Copilot** | Hard spend limits, ROI analytics, AI Flex Plan budget allocation, Agent Builder & Cowork | [Presentations](./presentations/README.md) |
| `14:00 – 14:30` | `30 min` | **Session D · Agentic Loop (Threadlight) & Citadel** | API usage, token budgets, throttling/quotas, Foundry Hosted Agents & runtime controls | [Presentations](./presentations/README.md) |
| `14:30 – 15:00` | `30 min` | **Session E · Microsoft Foundry IQ Live Demo** | Zero-key Foundry Project, AI Search KB, Fabric Federation, Multi-Agent & Guardrails | [Zava Retail L300](./standard-l300-zava-retail/foundry-iq/README.md) · [Contoso Stream B](./stream-b-foundry-iq/README.md) |

> **Hands-On Build Moves to Our Follow-Up Event:** With a full card of live team tech demos during the Immersion Day, the three hands-on build tracks below (**Stream A: Fabric IQ**, **Stream B: Foundry IQ**, and **Stream C: GitHub Copilot vs Claude**) serve as the companion kit for our dedicated **Azure GenAI Hackathon (February 2027)**.

---

## 🚀 Attendee Quickstart (Follow Along on the Hackathon Tenant)

Complete these two short setup guides before starting either hands-on stream:

1. **[Step 1: VS Code, GitHub Account & GitHub Golden Ticket (Copilot License)](./onboarding/01-vscode-and-copilot-setup.md)**  
   Install VS Code, redeem your **GitHub Golden Ticket** to activate GitHub Copilot, clone this repository, and open Copilot Chat in Agent Mode.
2. **[Step 2: Hackathon Tenant Sign-In & Portal Access](./onboarding/02-hackathon-tenant-access.md)**  
   Sign in with your assigned attendee account (`hackuser01@contosopharma.onmicrosoft.com` through `hackuser10@contosopharma.onmicrosoft.com`) to access Microsoft Fabric and Microsoft Foundry.

---

## 🧪 Choose Your Demo / Hackathon Track (Two Side-by-Side Options)

This repository includes **two complete, zero-customer-name, 100% synthetic demo tracks** so facilitators can pick the cleanest fit for their audience:

1. **[Standard Microsoft L300 Track — Zava Retail (`standard-l300-zava-retail/`)](./standard-l300-zava-retail/README.md)** *(Recommended for pure "Art of the Possible" platform demos)* — Aligned directly to Microsoft's official **Fabric IQ** & **Foundry IQ** L300 TechLabs (15 Zava Retail entities, Black Friday Return Policy, `Supervisor-Agent` → `Sales-Associate` / `Rewards-Campaign` / `Inventory` workflow, zero pharma domain specifics).
2. **Sanitized Contoso Synthetic Healthcare Track (`stream-a-fabric-iq/` & `stream-b-foundry-iq/` below)** — 100% fictional Contoso cold-chain products (`ContosoVax-A`, `ContosoOptix`, `ContosoDerma`, `ContosoBioPen`), fictional regions (`North/West/East Region`), and synthetic regulatory rules (`NRA/ERA`).

### Stream A — [Microsoft Fabric IQ](./stream-a-fabric-iq/README.md)
*Unify structured & streaming operational data into a business ontology, graph database, Data Agent, and real-time Operations Agent.*

| Exercise | Guide | What You Build |
|---|---|---|
| **Ex 1** | [Workspace & Lakehouse](./stream-a-fabric-iq/labs/01-workspace-and-lakehouse.md) | Provision your Fabric workspace, create a schema-enabled Lakehouse, and generate the Contoso Pharma operational dataset |
| **Ex 2** | [Eventhouse & Real-Time Telemetry](./stream-a-fabric-iq/labs/02-eventhouse-and-realtime.md) | Create an Eventhouse KQL database and stream cold-chain temperature & batch yield telemetry |
| **Ex 3** | [Fabric IQ Ontology & Graph](./stream-a-fabric-iq/labs/03-ontology-and-graph.md) | Deploy the 7-entity, 7-relationship Contoso Pharma Ontology via REST API notebook and run multi-hop GQL queries |
| **Ex 4** | [Fabric Data Agent](./stream-a-fabric-iq/labs/04-fabric-data-agent.md) | Ground a Fabric Data Agent on your Ontology with curated AI Instructions and validate natural-language reasoning |
| **Ex 5** | [Operations Agent](./stream-a-fabric-iq/labs/05-operations-agent.md) | Configure a real-time Operations Agent to detect cold-chain excursions and alert Microsoft Teams |

### Stream B — [Microsoft Foundry IQ](./stream-b-foundry-iq/README.md)
*Ground multi-agent AI reasoning in governed enterprise SOPs, regulatory documents, and federated Fabric operational data.*

| Exercise | Guide | What You Build |
|---|---|---|
| **Ex 1** | [Foundry Foundation & Models](./stream-b-foundry-iq/labs/01-foundry-foundation.md) | Connect to the shared Microsoft Foundry Project, verify `gpt-4.1` and `text-embedding-3-large` deployments, and test Entra ID auth |
| **Ex 2** | [Foundry IQ Knowledge Base](./stream-b-foundry-iq/labs/02-foundry-iq-knowledge-base.md) | Upload & index Contoso Pharma SOPs in Azure AI Search, create an Agentic Knowledge Base, and connect Fabric operational data |
| **Ex 3** | [Multi-Agent Orchestration](./stream-b-foundry-iq/labs/03-multi-agent-orchestration.md) | Run a Supervisor Agent coordinating Cold-Chain, GMP Quality, and Supply Allocation specialists with full citation traces |
| **Ex 4** | [Observability, Evals & Guardrails](./stream-b-foundry-iq/labs/04-observability-and-guardrails.md) | Validate groundedness, prompt-injection shields, and auditability for regulated pharma AI |

### Stream C — [GitHub Copilot (App & VS Code) vs Claude: MCPs, Skills & Vibe-Coding](./stream-c-copilot-vs-claude/README.md)
*Evaluate GitHub Copilot head-to-head against Claude (model choice, cost, Gemini 4 Neon vs latest Claude Opus) while wiring MCPs, Skills, a 5-slide team deck, and a vibe-coded Fabric Excel-to-App solution.*

| Lab | Guide | What You Build |
|---|---|---|
| **Lab 01** | [Copilot vs Claude, MCPs & Skills](./stream-c-copilot-vs-claude/labs/01-copilot-vs-claude-and-setup.md) | Use GitHub Copilot App/CLI or VS Code, connect **Draw.io**, **Microsoft Learn**, **Context7**, **PowerPoint**, and **Work IQ** MCPs, and run a classic `.claude/skills/` skill natively |
| **Lab 02** | [Use Case 1 — 5-Slide Frontier Team Deck](./stream-c-copilot-vs-claude/labs/02-use-case-1-frontier-deck.md) | Generate & refine a custom **5-slide `.pptx`** + Draw.io diagram for your own team (benchmarking **Gemini 4 Neon** vs **latest Claude Opus**) |
| **Lab 03** | [Use Case 2 — Vibe-Code a Fabric Web App From Excel](./stream-c-copilot-vs-claude/labs/03-use-case-2-vibe-code-fabric-app.md) | Turn a multi-sheet operational Excel workbook into an **Entra-authenticated browser app** that captures data, runs transformations, syncs to **Fabric OneLake**, and renders live reports |

---

## 🏗️ Facilitator Resources

- **[Presentations & Live Demo Walkthrough PDFs](./presentations/README.md)** — Reproducible interactive PowerPoint deck generator (`build_deck.py`) + public screen-by-screen walkthrough & infographic PDF ([`Microsoft-IQ-Live-Demo-Walkthrough-Guide.pdf`](./presentations/Microsoft-IQ-Live-Demo-Walkthrough-Guide.pdf))
- **[Infrastructure & Provisioning Scripts](./infra/README.md)** — Bicep templates + PowerShell scripts to provision 10 attendee accounts, shared Azure AI Foundry / AI Search / Storage resources, Fabric workspaces, and post-event cleanup
- **[Facilitator Checklist (`ToDo.md`)](./ToDo.md)** — Pre-flight checklist to prepare your workshop environment and room logistics

---

## Public Repository Hygiene

- **Public examples:** blank configuration templates and synthetic demonstration data only.
- **Local-only:** populated environment files, attendee credentials, customer decks, internal runbooks and their dedicated builders, uploaded workbooks, and local media.
- **Before publishing:** clear notebook outputs and execution counts; remove live tenant/resource identifiers, endpoints, personal paths, and customer material from source files, notebook metadata, and generated documents.
- **Private files:** retained locally through ignore rules, not deleted; previously committed content remains in Git history.

---

*All datasets, policies, retail catalogs, and synthetic records across both tracks (`standard-l300-zava-retail/` and `stream-a`/`stream-b` Contoso) are 100% synthetic training data created exclusively for educational workshop demonstrations.*
