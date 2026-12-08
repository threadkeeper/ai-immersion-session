"""
Ask a published Fabric Data Agent questions from the command line via its MCP endpoint.

The retired OpenAI Assistants endpoint (HTTP 410) is replaced by the data agent MCP server:
  https://api.fabric.microsoft.com/v1/mcp/workspaces/{workspaceId}/dataagents/{dataAgentId}/agent

Verifies Lab 1 Ex 04 (`Ontology_DataAgent`) and Lab 2 Ex 1 (`Retail_DataAgent`) without the portal.

Usage:
    pip install mcp azure-identity python-dotenv
    az login
    python ask_data_agent.py --agent Ontology_DataAgent "Which customer generated the highest total sales amount?"
    python ask_data_agent.py --agent Ontology_DataAgent --all-lab-prompts
    python ask_data_agent.py --agent Retail_DataAgent --all-lab-prompts
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import subprocess
import urllib.request
from pathlib import Path

from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.streamable_http import create_mcp_http_client, streamable_http_client

REPO_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(REPO_ROOT / ".env", override=False)

API = "https://api.fabric.microsoft.com/v1"

LAB1_PROMPTS = [
    "Which customer generated the highest total sales amount?",
    "Which products are frequently returned and impacting revenue?",
    "Which regions are underperforming in sales?",
    "Which products are at risk of stockout?",
    "Which stores have the highest number of orders?",
]
LAB2_PROMPTS = LAB1_PROMPTS[1:]


def _token() -> str:
    az = shutil.which("az") or shutil.which("az.cmd")
    cmd = [az, "account", "get-access-token", "--resource", "https://api.fabric.microsoft.com",
           "--query", "accessToken", "-o", "tsv"]
    tenant = os.getenv("AZURE_TENANT_ID", "").strip()
    if tenant:
        cmd += ["--tenant", tenant]
    return subprocess.check_output(cmd, text=True).strip()


def _get(url: str, token: str) -> dict:
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode())


def find_workspace(token: str, name: str) -> str:
    for ws in _get(f"{API}/workspaces", token)["value"]:
        if ws["displayName"] == name:
            return ws["id"]
    raise SystemExit(f"Workspace '{name}' not found")


def find_agent(token: str, workspace_id: str, name: str) -> str:
    for item in _get(f"{API}/workspaces/{workspace_id}/items", token)["value"]:
        if item["type"] == "DataAgent" and item["displayName"] == name:
            return item["id"]
    raise SystemExit(f"Data agent '{name}' not found")


async def ask_all(token: str, workspace_id: str, agent_id: str, questions: list[str]) -> None:
    url = f"{API}/mcp/workspaces/{workspace_id}/dataagents/{agent_id}/agent"
    http_client = create_mcp_http_client(headers={"Authorization": f"Bearer {token}"})
    async with http_client, streamable_http_client(url, http_client=http_client) as streams:
        async with ClientSession(streams[0], streams[1]) as session:
            await session.initialize()
            tool = (await session.list_tools()).tools[0]
            schema = getattr(tool, "input_schema", None) or getattr(tool, "inputSchema", None) or {}
            props = schema.get("properties", {})
            arg = next(iter(schema.get("required", []) or props), "userQuestion")
            print(f"[MCP] tool={tool.name} arg={arg}")
            for question in questions:
                print("=" * 80)
                print("Q:", question)
                result = await session.call_tool(tool.name, {arg: question})
                print("\n".join(c.text for c in result.content if getattr(c, "text", None)))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", default=os.getenv("ZAVA_FABRIC_WORKSPACE_NAME", "ws-zava-retail-fabric-iq"))
    parser.add_argument("--agent", default="Ontology_DataAgent")
    parser.add_argument("--all-lab-prompts", action="store_true")
    parser.add_argument("question", nargs="?")
    args = parser.parse_args()

    token = _token()
    ws = find_workspace(token, args.workspace)
    agent = find_agent(token, ws, args.agent)
    if args.all_lab_prompts:
        questions = LAB1_PROMPTS if args.agent == "Ontology_DataAgent" else LAB2_PROMPTS
    else:
        questions = [args.question or LAB1_PROMPTS[0]]
    asyncio.run(ask_all(token, ws, agent, questions))


if __name__ == "__main__":
    main()
