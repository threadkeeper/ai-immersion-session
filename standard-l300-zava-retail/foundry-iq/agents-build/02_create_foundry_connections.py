"""
02 — Create the Foundry project connections that Lab 2 Exercise 4 needs (replaces portal clicks):

    1. foundry-lab-kb-mcp   RemoteTool / ProjectManagedIdentity -> foundry-lab-knowledgebase MCP endpoint
    2. fabriciq_dataagent   RemoteTool / UserEntraToken        -> Retail_DataAgent MCP endpoint (Fabric IQ)

and grants the Foundry project's managed identity `Search Index Data Reader` on Azure AI Search, which the
knowledge-base MCP tool requires (a role scoped to a single knowledge base does not work).

It also writes agents-build/parameters.env (gitignored) with the values agents.py needs.

The classic "Microsoft Fabric data agent" tool was scheduled for deprecation on Nov 6, 2026; the Fabric IQ
tool pointed at the data agent's MCP endpoint is the supported replacement.

Usage:
    az login
    python 02_create_foundry_connections.py
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import urllib.request
from pathlib import Path

import requests
from dotenv import load_dotenv

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[2]
load_dotenv(REPO_ROOT / ".env", override=False)

ARM_API = "2025-10-01-preview"
SEARCH_API = "2026-11-01-preview"
KB_NAME = "foundry-lab-knowledgebase"
KB_CONN = "foundry-lab-kb-mcp"
FABRIC_CONN = "fabriciq-dataagent"  # ARM connection names allow only alphanumerics, dashes and dots
SEARCH_INDEX_DATA_READER = "1407120a-92aa-4202-b7e9-c0e197c71c8f"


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
    sub = os.environ["AZURE_SUBSCRIPTION_ID"]
    rg = os.environ["AZURE_RESOURCE_GROUP"]
    project_endpoint = os.environ["MICROSOFT_FOUNDRY_PROJECT_ENDPOINT"].rstrip("/")
    search_ep = os.environ["AZURE_SEARCH_SERVICE_ENDPOINT"].rstrip("/")
    search_name = search_ep.split("//")[1].split(".")[0]
    account = project_endpoint.split("//")[1].split(".")[0]
    project = project_endpoint.rsplit("/", 1)[1]
    project_id = (f"/subscriptions/{sub}/resourceGroups/{rg}/providers/Microsoft.CognitiveServices/"
                  f"accounts/{account}/projects/{project}")
    arm = token("https://management.azure.com")

    # 1. Project managed identity -> Search Index Data Reader on the search service
    proj = requests.get(f"https://management.azure.com{project_id}?api-version={ARM_API}",
                        headers={"Authorization": f"Bearer {arm}"}, timeout=60).json()
    principal = (proj.get("identity") or {}).get("principalId")
    search_scope = f"/subscriptions/{sub}/resourceGroups/{rg}/providers/Microsoft.Search/searchServices/{search_name}"
    if principal:
        have = az("role", "assignment", "list", "--assignee", principal, "--scope", search_scope,
                  "--query", "[?roleDefinitionName=='Search Index Data Reader'] | length(@)", "-o", "tsv")
        if have == "0":
            az("role", "assignment", "create", "--assignee-object-id", principal,
               "--assignee-principal-type", "ServicePrincipal", "--role", SEARCH_INDEX_DATA_READER,
               "--scope", search_scope)
            print(f"[RBAC] Granted Search Index Data Reader to project identity {principal}")
        else:
            print("[RBAC] Project identity already has Search Index Data Reader")
    else:
        print("[WARN] Project has no system-assigned identity; grant Search Index Data Reader manually.")

    # 2. Knowledge base MCP connection
    kb_mcp = f"{search_ep}/knowledgebases/{KB_NAME}/mcp?api-version={SEARCH_API}"
    put_connection(project_id, KB_CONN, {
        "authType": "ProjectManagedIdentity", "category": "RemoteTool", "target": kb_mcp,
        "isSharedToAll": True, "audience": "https://search.azure.com/", "metadata": {"ApiType": "Azure"},
    }, arm)

    # 3. Fabric IQ connection to Retail_DataAgent (published data agent MCP endpoint)
    ftok = token("https://api.fabric.microsoft.com")
    ws_name = os.getenv("ZAVA_FABRIC_WORKSPACE_NAME", "ws-zava-retail-fabric-iq")
    ws = next(w for w in fabric_get("/workspaces", ftok)["value"] if w["displayName"] == ws_name)
    agent = next(i for i in fabric_get(f"/workspaces/{ws['id']}/items", ftok)["value"]
                 if i["type"] == "DataAgent" and i["displayName"] == "Retail_DataAgent")
    fabric_mcp = f"https://api.fabric.microsoft.com/v1/mcp/workspaces/{ws['id']}/dataagents/{agent['id']}/agent"
    put_connection(project_id, FABRIC_CONN, {
        "category": "RemoteTool", "authType": "UserEntraToken", "target": fabric_mcp,
        "audience": "https://analysis.windows.net/powerbi/api", "isSharedToAll": True,
    }, arm)

    # 4. parameters.env for agents.py (gitignored)
    model = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4.1")
    env_text = (
        f'endpoint="{project_endpoint}"\n'
        f'server_label="knowledge-base"\n'
        f'server_url="{kb_mcp}"\n'
        f'project_connection_id="{KB_CONN}"\n'
        f'fabric_connection_name="{FABRIC_CONN}"\n'
        f'gpt-4o-model="{model}"\n'
        f'fabric_tool_mode="fabric_iq"\n'
    )
    (SCRIPT_DIR / "parameters.env").write_text(env_text, encoding="utf-8")
    print(f"[OK] Wrote {SCRIPT_DIR / 'parameters.env'} (gitignored). Next: python ./agents.py --include-supervisor")


if __name__ == "__main__":
    main()
