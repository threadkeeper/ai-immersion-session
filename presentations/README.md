# Presentations — Contoso Pharma AI Immersion Session

This folder contains the reproducible Python generator for the **15-slide corporate Microsoft-style interactive deck** (`10:00 – 15:00` full immersion schedule).

## Design Highlights

- **Corporate Microsoft Fluent Light Theme:** Crisp white canvas, `#0078D4` Microsoft Blue, `#242424` charcoal typography, subtle `#F3F2F1` cards, Segoe UI.
- **Bullet Points Only:** Zero dense paragraphs or fine print—4 concise bullets per topic paired with a dedicated product visual or diagram.
- **Click-to-Reveal PowerPoint Animations:** Every discussion slide opens with **only the Heading + Discussion Question** visible. Click **Next** once to reveal the bullet points and visual together!
- **All 3 Hands-On Streams Included:** Covers Stream A (Fabric IQ), Stream B (Foundry IQ), Stream C (GitHub Copilot vs Claude), and the dedicated Agentic Loop (Threadlight) deep dive.

## Walkthrough Guides (PDFs — Fabric IQ & Foundry IQ L300 Flow)

- **[`Microsoft-IQ-Live-Demo-Walkthrough-Guide.pdf`](./Microsoft-IQ-Live-Demo-Walkthrough-Guide.pdf)** *(Public · 12 landscape 16:9 pages)* — Screen-by-screen click guide for both **Fabric IQ** and **Foundry IQ** with pull-up notebook infographic pages, Fabric Data Agent instructions & queries anatomy, declarative Foundry Agent YAML & code objects breakdowns, multi-agent OpenTelemetry live trace waterfall, red-team guardrails summary, self-paced repo map, and clickable numbered references (`[1]`–`[10]`).
- **`INTERNAL-Facilitator-Demo-Runbook.pdf`** *(Gitignored · 13 pages)* — Facilitator-only edition adding a live Session Launchpad page with tenant sign-in accounts, direct Azure/Fabric/Foundry portal links, Eventhouse Query URI, and copy-paste terminal commands. Generated locally via [`build_walkthrough_pdfs.py`](./build_walkthrough_pdfs.py):
  ```powershell
  # Regenerate public PDF:
  uv run python presentations/build_walkthrough_pdfs.py --mode public

  # Regenerate local gitignored internal facilitator PDF (reads live endpoints from local .env):
  uv run --with python-dotenv python presentations/build_walkthrough_pdfs.py --mode internal --tenant-domain <TENANT> --admin-upn <UPN> --demo-ws-id <WS_ID> --fabric-capacity <CAP_NAME> --eventhouse-uri <KUSTO_URI>
  ```

---

## Files (Interactive Slide Deck)

- **[`build_deck.py`](./build_deck.py)** — Reproducible `python-pptx` generator with OOXML click-to-reveal animations, fitted visuals, and embedded **Facilitator Speaker Notes** on every slide.
- **`Contoso-Pharma-AI-Immersion-Frontier-Session.pptx`** & **`assets/`** *(both gitignored)* — Generated locally so facilitators can safely embed speaker names, local product visuals, and a private GitHub Golden Ticket QR code on Slide 15 without exposing private info in the public repository.

### Generate Locally

```powershell
# Clean generic deck
uv run --with python-pptx --with pillow python presentations/build_deck.py

# Facilitator deck with speaker names + private Golden Ticket QR code (stays local & gitignored!)
uv run --with python-pptx --with "qrcode[pil]" --with pillow python presentations/build_deck.py `
  --opening-partner "Opening Partner" `
  --lead-speaker "Lead Name" `
  --co-speaker "Co-Lead Name" `
  --golden-ticket-url "https://YOUR-PRIVATE-GOLDEN-TICKET-LINK"
```

---

## Deck Blueprint (15 Slides · 10:00 – 15:00)

| Slide | Section | Topic | Click-to-Reveal? |
|---|---|---|---|
| **01** | Title | From "Break or Breach" to the Frontier Enterprise | No |
| **02** | Schedule | 10:00–15:00 Agenda (Opening · 30m Break · Fabric IQ · Threadlight \* · 60m Lunch · Foundry IQ \* · Labs \*) | No |
| **03** | Opener | CrowdStrike "Break or Breach" Phase (Nov 2026) | Yes (Question → Bullets + Chart) |
| **04** | IQ (1/4) | **Work IQ** — Collaboration & Work Activity Signals | Yes (Question → Bullets + Visual) |
| **05** | IQ (2/4) | **Fabric IQ** — Unified Data, Ontology & Real-Time Ops | Yes (Question → Bullets + Visual) |
| **06** | IQ (3/4) | **Foundry IQ** — Governed Knowledge Bases & Retrieval | Yes (Question → Bullets + Visual) |
| **07** | IQ (4/4) | **Web IQ** — Live Grounded External Signals via MCP | Yes (Question → Bullets + Visual) |
| **08** | Frontier (1/6) | **Autopilot** — Cloud-Hosted Digital Teammate | Yes (Question → Bullets + Visual) |
| **09** | Frontier (2/6) | **Agent 365 Business Analytics** — AI Observability & FinOps | Yes (Question → Bullets + Visual) |
| **10** | Frontier (3/6) | **Project Perception** — Red/Blue/Green & Guardian Agents | Yes (Question → Bullets + Visual) |
| **11** | Frontier (4/6) | **GitHub Copilot Fusion & Review Agent** — Multi-Model | Yes (Question → Bullets + Visual) |
| **12** | Frontier (5/6) | **Azure SRE Agent** — Teams Teammate, A2A & Multi-Cloud | Yes (Question → Bullets + Visual) |
| **13** | Frontier (6/6) | **Agentic Loop (a.k.a. Threadlight)** — Pilot to Production | Yes (Question → Bullets + Visual) |
| **14** | Hands-On | **All 3 Streams Overview** (Fabric IQ · Foundry IQ · Copilot vs Claude) | No |
| **15** | Launch | **Hands-On Launch & GitHub Golden Ticket QR Code** | No |

---

## Public Sources & References

All product facts and architecture content are grounded exclusively in publicly available **Microsoft Learn**, **Microsoft Official Blog**, **Microsoft Security Blog**, **Microsoft Ignite 2026**, **GitHub Blog**, and public industry commentary. See [`../ToDo.md`](../ToDo.md) for pre-session facilitator readiness steps.
