# Lab 01: GitHub Copilot (App & VS Code) vs Claude — Honest Comparison, MCPs & Skills

**Estimated Time:** 15 minutes  
**Goal:** Understand honestly where **GitHub Copilot** beats **Claude** (and where Claude still shines), pick your interface (**GitHub Copilot App / CLI** or **VS Code**), connect your **MCP servers**, and verify all **3 Agent Skills** are loaded.

---

## 1. Candid Comparison: GitHub Copilot vs Claude (Late 2026)

We want an **open, engineering-honest** comparison—no vendor hype:

| Dimension | GitHub Copilot (App / CLI / VS Code) | Claude (Desktop / Cowork / Code) | Takeaway for Enterprise IT |
|---|---|---|---|
| **Model Choice** | **Multi-model in one seat:** OpenAI (`GPT-5.6` / `GPT-6.1`), Anthropic (**Claude Sonnet & latest Opus**), Google (**Gemini 4 Neon**), plus **Copilot Fusion** auto-routing | **Single-vendor:** Claude models only (Haiku / Sonnet / Opus) | **Copilot wins decisively on model choice**—you can literally run Claude Opus *inside* Copilot AND switch to Gemini 4 Neon or GPT in 1 click! |
| **Model Cost & Seat Pricing** | **~$10/mo Pro · $19/mo Business · $39/mo Enterprise/Pro+** (AI credits / request multipliers; Copilot Fusion reduces token spend ~40–50%) | **~$20/mo Pro · $100–$200/mo Max 5×/20× · ~$150/mo Business** for heavy agentic coding | **Copilot is 50–80% cheaper at enterprise scale** and avoids surprise per-seat Max overages |
| **Skills Compatibility** | Loads `.github/skills/`, **`.claude/skills/`**, and `.agents/skills/` natively! | Loads `.claude/skills/` | Skills written for Claude work **as-is** in GitHub Copilot |
| **MCP Ecosystem** | Remote HTTP MCPs (including inline **MCP Apps** like Draw.io in VS Code) + local stdio MCPs + org-level MCP governance | Deep native MCP support (Tools, Resources, Prompts, OAuth + **MCP Tool Search** token compression) | **Tie / Context-dependent:** Claude has slightly richer MCP protocol features (Tool Search/Resources); Copilot has strong enterprise/org governance |
| **IDE & GitHub Native Workflows** | Deep inline completions across VS Code, Visual Studio, JetBrains, Xcode + native PR Review Agent, GitHub Issues Cloud Agent & Actions | Strong terminal-first Claude Code + polished Desktop Artifacts UI + checkpoint rollback + Max 5× parallel Agent Teams (1M context) | **Claude shines** for single-vendor desktop Artifacts UX & long autonomous terminal loops; **Copilot shines** for multi-IDE teams, GitHub PR workflows, multi-model cost control & Microsoft Entra/Agent 365 governance |

### 💡 Our Recommended Live Experiment Today: **Gemini 4 Neon vs Latest Claude Opus**

One of Copilot's biggest superpowers is **switching models mid-workflow**. During Use Case 1 (5-slide deck) and Use Case 2 (vibe-coding the Fabric app), we strongly encourage you to run the **same prompt** on two models and compare:
1. **Google `Gemini 4 Neon`** — Fast, strong spatial/visual design reasoning, high context efficiency, lower credit burn per iteration; fantastic for rapid vibe-coding UIs, layouts, and slide decks.
2. **Anthropic `Claude Opus` (latest Opus available in your model picker)** — Deep multi-file architectural reasoning and nuanced prose; higher credit multiplier per request, so great for complex transformations or tough bug hunts.

> **Pro Tip:** Don't stay pinned to the most expensive model for every tweak! Use **Copilot Fusion** (or **Gemini 4 Neon**) for rapid visual/UI iteration, and pull in **Claude Opus** when you want a deep architectural critique—all without changing tools or paying for two subscriptions.

---

## 2. Choose Your Surface: GitHub Copilot App / CLI vs VS Code

Both options use the exact same repo, the exact same **3 Skills**, and the exact same **MCP servers**. Pick whichever feels best (or try both!).

### Option A — GitHub Copilot Desktop / CLI App (Direct Competitor to Claude Desktop / Claude Code)

If you want a standalone, editor-free agentic workspace (just like Claude Desktop / Claude Code):

1. Open the **GitHub Copilot App** (or launch Copilot CLI in any terminal inside your cloned `ai-immersion-session` folder):
   ```powershell
   copilot
   ```
   *(If you're using GitHub CLI: `gh copilot` or install the standalone Copilot CLI / GitHub Copilot App via [github.com/features/copilot/cli](https://github.com/features/copilot/cli).)*
2. Switch models anytime with `/model` — try selecting **Gemini 4 Neon** first, then compare with **Claude Opus**!
3. Install MCP servers in **one command** (or copy our prebuilt config):
   ```powershell
   # Copy our ready-to-use MCP config into your Copilot CLI/App config folder
   New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.copilot" | Out-Null
   Copy-Item .\stream-c-copilot-vs-claude\mcp-configs\copilot-cli-mcp-config.json "$env:USERPROFILE\.copilot\mcp-config.json"
   ```
   *(Optional Plugin Marketplace one-liners for Copilot CLI/App:)*
   ```powershell
   copilot plugin marketplace add microsoft/work-iq
   copilot plugin install workiq@work-iq

   copilot plugin marketplace add jgraph/drawio-mcp
   copilot plugin install drawio@drawio
   ```
4. Verify your loaded MCPs and Skills inside the Copilot App/CLI:
   - Run `/mcp` → confirm `microsoft-learn`, `drawio`, `context7`, `powerpoint`, and `workiq` appear.
   - Run `/skills` → confirm all **3 skills** appear (`claude-executive-craft` from `.claude/skills/`, plus `frontier-pptx-builder` and `architecture-diagrammer` from `.github/skills/`!).

---

### Option B — GitHub Copilot in VS Code (Zero-Friction IDE + Inline Draw.io Diagrams!)

If you want side-by-side file editing, live browser preview, and **inline Draw.io diagrams rendered right inside chat**:

1. Open the `ai-immersion-session` folder in **VS Code** (or launch a **GitHub Codespace** — `.devcontainer/devcontainer.json` already has Python, Azure CLI, and Copilot ready!).
2. Open **[`.vscode/mcp.json`](../../.vscode/mcp.json)** in VS Code — notice the **Start** CodeLens button above each MCP server!
3. Click **Start** on these **zero-auth instant MCPs** first:
   - **`microsoft-learn`** (`https://learn.microsoft.com/api/mcp`) — Live Microsoft Azure/Fabric docs
   - **`drawio`** (`https://mcp.draw.io/mcp`) — Renders interactive Draw.io diagrams **inline in Copilot Chat**!
   - **`context7`** (`https://mcp.context7.com/mcp`) — Live FastAPI / Chart.js / python-pptx docs
   - **`powerpoint`** (`uvx --from office-powerpoint-mcp-server ppt_mcp_server`) — Requires `uv` installed locally (or skip and let Copilot use `python-pptx` directly via our skill!)
4. *(Optional — M365 Tenant Required)* Click **Start** on **`workiq`** (`npx -y @microsoft/workiq@latest mcp`):
   > **Workshop Tip:** Work IQ connects to Microsoft 365 emails, Teams, and meetings and requires Node.js 18+ plus an M365 account with tenant consent. If your hackathon tenant (`contosopharma.onmicrosoft.com`) does not have M365 mailboxes or admin consent enabled, **don't get stuck!** Use `microsoft-learn`, `drawio`, `context7`, and `powerpoint` for the full demo—they work everywhere with zero M365 friction!
5. Open **Copilot Chat** (`Ctrl+Alt+I`), switch to **Agent** mode, click the **Model Picker**, and check that you can see **Gemini 4 Neon**, **Claude Opus**, **GPT**, and **Copilot Fusion**.

---

## 3. Quick Smoke Test (Verify MCPs + Classic Claude Skill Work!)

Paste this single test prompt into **GitHub Copilot App** OR **VS Code Copilot Chat (Agent Mode)**:

```prompt
Using the claude-executive-craft skill and the microsoft-learn MCP, give me a 3-bullet executive summary of Microsoft Fabric User Data Functions, and then use the drawio MCP to sketch a 4-box flow: Browser User -> Web App -> Fabric OneLake -> Power BI Report.
```

Watch Copilot:
1. Load the classic `.claude/skills/claude-executive-craft/SKILL.md` skill natively
2. Call `microsoft-learn` MCP for live Microsoft Learn facts
3. Call `drawio` MCP to render an interactive Draw.io diagram!

---

## ✅ Lab 01 Checklist
- [ ] Opened GitHub Copilot App/CLI **or** VS Code Agent Mode
- [ ] Started at least `microsoft-learn` and `drawio` MCP servers (plus `context7` / `powerpoint` / `workiq` as desired)
- [ ] Confirmed all 3 skills (`claude-executive-craft`, `frontier-pptx-builder`, `architecture-diagrammer`) are discovered
- [ ] Verified model switching (e.g., **Gemini 4 Neon** & **latest Claude Opus**)

➡️ **Next:** [Lab 02 — Use Case 1: Build Your Team's 5-Slide Frontier PowerPoint Deck](./02-use-case-1-frontier-deck.md)
