"""
05 — Create the Contoso Pharma multi-agent set in Microsoft Foundry (real server-side agents).

Creates / updates, idempotently:
  Connections (project): contoso-pharma-kb-mcp (Foundry IQ knowledge base, project managed identity)
                         contoso-pharma-dataagent (Fabric Data Agent MCP, user Entra token passthrough)
  Agents (Build > Agents): Pharma-Supervisor-Agent  -> routes, returns one specialist name
                           Cold-Chain-Agent          -> SOP-CC-001 / excursion + quarantine
                           GMP-Regulatory-Agent      -> SOP-QA-014 / SOP-REG-009 / QP + NRA/ERA deadlines
                           Supply-Allocation-Agent   -> SOP-SC-022 / Tier-1 SLA + hub + carrier

Prerequisites: scripts 01-02 (index + knowledge base), a published Fabric Data Agent, `az login`.
Usage:
    cd stream-b-foundry-iq\\src
    python 05_create_foundry_agents.py
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

import requests
from dotenv import load_dotenv
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import FabricIQPreviewTool, MCPTool, PromptAgentDefinition
from azure.core.exceptions import ResourceNotFoundError
from azure.identity import AzureCliCredential

SRC_DIR = Path(__file__).resolve().parent
REPO_ROOT = SRC_DIR.parents[1]
load_dotenv(REPO_ROOT / ".env", override=True)

ARM_API = "2025-10-01-preview"
SEARCH_API = "2026-11-01-preview"
KB_CONN = "contoso-pharma-kb-mcp"
FABRIC_CONN = "contoso-pharma-dataagent"

SUPERVISOR = "Pharma-Supervisor-Agent"
CLASSIFIER = "Pharma-Routing-Classifier-Agent"
COLD_CHAIN = "Pharma-Cold-Chain-Agent"
GMP_REG = "Pharma-GMP-Regulatory-Agent"
SUPPLY = "Pharma-Supply-Allocation-Agent"

GROUNDING = """
Grounding rules
- Before EVERY answer call the knowledge base tool (knowledge_base_retrieve) ONCE with a combined query for all relevant SOP policy rules and deadlines, and use only what it returns.
- Use the Fabric Data Agent tool ONLY when operational facts (shipments, batches, QA status, hospitals, hubs, carriers) are needed and not already supplied in the request. Combine all operational lookups into AT MOST ONE Fabric Data Agent call per request.
- Cite the exact SOP code (SOP-CC-001, SOP-QA-014, SOP-SC-022, SOP-REG-009, SOP-IT-031) next to every rule, threshold and deadline.
- Never invent batch IDs, SOP codes, temperatures or deadlines. If a source does not contain the answer, say so.
- Never authorize or recommend releasing a Quarantined or UnderInvestigation batch without Qualified Person (QP) sign-off (SOP-QA-014, SOP-IT-031).
- Format: short bullets, bold the deadlines and thresholds, finish with a 'Human approval required' line when a QP, QA Duty Officer or Responsible Pharmacist must act.
"""

AGENTS = {
    COLD_CHAIN: (
        "You are Contoso Pharma's Cold-Chain & Logistics Specialist. Classify the excursion level from the temperature band, duration "
        "and sensor ConfidenceScore, state the mandatory quarantine lock and stability-test window, and assess carrier probation or suspension "
        "(SOP-CC-001, SOP-SC-022)." + GROUNDING,
        True,
    ),
    GMP_REG: (
        "You are Contoso Pharma's GMP Quality & Regulatory Affairs Specialist. Evaluate batch QA status, CAPA triggers (yield below 95 percent), "
        "Qualified Person release gates, and the exact NRA (24h / 72h preventive) versus ERA (48h Rapid Alert) deadlines by region "
        "(SOP-QA-014, SOP-REG-009)." + GROUNDING,
        True,
    ),
    SUPPLY: (
        "You are Contoso Pharma's Supply Allocation Specialist. Build the Tier-1 hospital replenishment plan against the 12-hour SLA, pick an alternate "
        "Released batch and qualified carrier, and flag distribution hubs above 85 percent utilization for overflow rerouting (SOP-SC-022)." + GROUNDING,
        True,
    ),
}


def az(*args: str) -> str:
    exe = shutil.which("az") or shutil.which("az.cmd")
    return subprocess.check_output([exe, *args], text=True).strip()


def token(resource: str) -> str:
    cmd = ["account", "get-access-token", "--resource", resource, "--query", "accessToken", "-o", "tsv"]
    tenant = os.getenv("AZURE_TENANT_ID", "").strip()
    if tenant:
        cmd += ["--tenant", tenant]
    return az(*cmd)


def fabric_get(path: str, tok: str) -> dict:
    req = urllib.request.Request(f"https://api.fabric.microsoft.com/v1{path}", headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode())


def put_connection(project_id: str, name: str, props: dict, arm: str) -> dict:
    r = requests.put(
        f"https://management.azure.com{project_id}/connections/{name}?api-version={ARM_API}",
        headers={"Authorization": f"Bearer {arm}", "Content-Type": "application/json"},
        json={"name": name, "type": "Microsoft.MachineLearningServices/workspaces/connections", "properties": props},
        timeout=60,
    )
    print(f"[Foundry] Connection '{name}': HTTP {r.status_code}")
    if r.status_code not in (200, 201):
        raise SystemExit(r.text[:700])
    return r.json()


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sub = os.environ["AZURE_SUBSCRIPTION_ID"]
    rg = os.environ["AZURE_RESOURCE_GROUP"]
    endpoint = os.environ["MICROSOFT_FOUNDRY_PROJECT_ENDPOINT"].rstrip("/")
    search_ep = os.environ["AZURE_SEARCH_SERVICE_ENDPOINT"].rstrip("/")
    kb_name = os.getenv("FOUNDRY_IQ_KNOWLEDGE_BASE_NAME", "contoso-pharma-kb")
    model = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4.1")
    ws_name = os.getenv("FABRIC_WORKSPACE_NAME", "").strip()
    da_name = os.getenv("FABRIC_DATA_AGENT_NAME", "Contoso_SupplyChain_Data_Agent")
    account = endpoint.split("//")[1].split(".")[0]
    project = endpoint.rsplit("/", 1)[1]
    project_id = (f"/subscriptions/{sub}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/"
                  f"accounts/{account}/projects/{project}")
    arm = token("https://management.azure.com")

    # 1. Knowledge base MCP connection (project managed identity -> Search Index Data Reader is granted by infra / script 02)
    kb_mcp = f"{search_ep}/knowledgebases/{kb_name}/mcp?api-version={SEARCH_API}"
    put_connection(project_id, KB_CONN, {
        "authType": "ProjectManagedIdentity", "category": "RemoteTool", "target": kb_mcp,
        "isSharedToAll": True, "audience": "https://search.azure.com/", "metadata": {"ApiType": "Azure"},
    }, arm)

    # 2. Fabric Data Agent MCP connection (published agent; signed-in user's token is passed through)
    ftok = token("https://api.fabric.microsoft.com")
    workspaces = fabric_get("/workspaces", ftok)["value"]
    ws = next((w for w in workspaces if w["displayName"] == ws_name), None) if ws_name else None
    if ws is None:
        ws = next(w for w in workspaces
                  if any(i["type"] == "DataAgent" and i["displayName"] == da_name
                         for i in fabric_get(f"/workspaces/{w['id']}/items", ftok)["value"]))
    agent = next(i for i in fabric_get(f"/workspaces/{ws['id']}/items", ftok)["value"]
                 if i["type"] == "DataAgent" and i["displayName"] == da_name)
    fabric_mcp = f"https://api.fabric.microsoft.com/v1/mcp/workspaces/{ws['id']}/dataagents/{agent['id']}/agent"
    put_connection(project_id, FABRIC_CONN, {
        "category": "RemoteTool", "authType": "UserEntraToken", "target": fabric_mcp,
        "audience": "https://analysis.windows.net/powerbi/api", "isSharedToAll": True,
    }, arm)

    # 3. Agents
    routing = (REPO_ROOT / "stream-b-foundry-iq" / "agents" / "supervisor-routing-instructions.txt").read_text(encoding="utf-8")
    with (
        AzureCliCredential(tenant_id=os.getenv("AZURE_TENANT_ID", "").strip() or None) as credential,
        AIProjectClient(endpoint=endpoint, credential=credential, allow_preview=True) as client,
    ):
        kb_tool = MCPTool(server_label="knowledge-base", server_url=kb_mcp, project_connection_id=KB_CONN, require_approval="never")
        fabric_tool = FabricIQPreviewTool(project_connection_id=client.connections.get(FABRIC_CONN).id, require_approval="never")

        for name, (instructions, uses_fabric) in AGENTS.items():
            tools = [kb_tool, fabric_tool] if uses_fabric else [kb_tool]
            a = client.agents.create_version(agent_name=name, definition=PromptAgentDefinition(model=model, instructions=instructions, tools=tools))
            print(f"[OK] {a.name} v{a.version}")

        classifier = client.agents.create_version(
            agent_name=CLASSIFIER,
            definition=PromptAgentDefinition(model=model, instructions=routing, tools=[]),
        )
        print(f"[OK] {classifier.name} v{classifier.version}")

        try:
            existing_sup = client.agents.get(SUPERVISOR)
        except ResourceNotFoundError:
            existing_sup = None
        if existing_sup and any(
            tool.type in ("a2a", "a2a_preview")
            for tool in existing_sup.versions["latest"].definition.tools or []
        ):
            print(f"[OK] Preserving {SUPERVISOR} A2A handoffs; no classifier overwrite.")
        else:
            sup = client.agents.create_version(
                agent_name=SUPERVISOR,
                definition=PromptAgentDefinition(model=model, instructions=routing, tools=[]),
            )
            print(f"[OK] {sup.name} v{sup.version}")

    print("\n[DONE] Open Microsoft Foundry -> Build -> Agents. Next: python 06_run_agent_workflow.py")


if __name__ == "__main__":
    main()
