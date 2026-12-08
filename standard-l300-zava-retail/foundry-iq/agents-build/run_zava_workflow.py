"""
Official L300 Lab 2 (Exercise 5) — Live Multi-Agent Workflow Orchestrator & Trace Runner

Code-first equivalent of `FoundryIQ-Workflow.yaml` for post-December 1, 2026 Microsoft Foundry
environments (where the preview declarative Workflows designer is retired).

Calls your REAL server-side Foundry agents created in Exercise 4:
  1. Invokes the original label-only router via the Foundry Responses API to classify intent
  2. Routes deterministically to `Sales-Associate-Agent`, `Rewards-Campaign-Agent`, or `Inventory-Agent`
  3. Executes that real Foundry specialist agent (with its live Foundry IQ MCP / Fabric IQ tools)
  4. Prints the routed agent, Response ID (searchable after trace ingestion in Foundry),
     and full grounded output across all 4 official Lab 2 Task 5.3 validation prompts.

Usage:
    cd standard-l300-zava-retail/foundry-iq/agents-build
    python ./run_zava_workflow.py
    python ./run_zava_workflow.py --prompt "Can you tell me Joe's customer loyalty tier and discount?"
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from azure.identity import AzureCliCredential, DefaultAzureCredential
from azure.ai.projects import AIProjectClient

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[2]

load_dotenv(REPO_ROOT / ".env", override=False)
if (SCRIPT_DIR / "parameters.env").exists():
    load_dotenv(SCRIPT_DIR / "parameters.env", override=True)

OFFICIAL_L300_PROMPTS = [
    "Hey! I'm planning to paint my living room but I'm not sure which color would look best. Can you recommend some paint shades?",
    "Can you tell me Joe's customer loyalty tier and discount?",
    "Which products are at risk of stockout, and how can we optimize inventory to avoid shortages?",
    "Which products are driving high return volumes that are impacting available inventory levels, and how should inventory planning be adjusted to minimize these returns?",
]

VALID_SPECIALISTS = {
    "Retail-Sales-Associate-Agent",
    "Retail-Rewards-Campaign-Agent",
    "Retail-Inventory-Agent",
}


def get_credential():
    tenant_id = os.getenv("AZURE_TENANT_ID", "").strip() or None
    try:
        cred = AzureCliCredential(tenant_id=tenant_id)
        cred.get_token("https://ai.azure.com/.default")
        return cred
    except Exception:
        return DefaultAzureCredential(
            exclude_visual_studio_code_credential=True,
            exclude_shared_token_cache_credential=True,
        )


def invoke_foundry_agent(project_client: AIProjectClient, agent_name: str, user_message: str) -> tuple[str, str, list[str]]:
    with project_client.get_openai_client(agent_name=agent_name) as openai_client:
        response = openai_client.responses.create(input=user_message)
        tools = []
        for item in response.output or []:
            kind = getattr(item, "type", "")
            if kind in ("mcp_call", "fabric_iq_preview_call", "fabric_dataagent_preview_call") or kind.endswith("_call"):
                err = getattr(item, "error", None)
                tools.append(f"{kind}:{getattr(item, 'name', '')}" + (f" ERROR={err}" if err else ""))
        return response.id, (response.output_text or "").strip(), tools


def run_single(project_client: AIProjectClient, user_prompt: str, idx: int, router_name: str = "Retail-Supervisor-Agent") -> None:
    print("=" * 84)
    print(f"PROMPT {idx}: {user_prompt}")

    sup_id, route_raw, _ = invoke_foundry_agent(project_client, router_name, user_prompt)
    route = route_raw.splitlines()[0].strip().strip('"\'`')
    print(f"[TRACE] {router_name} (response_id={sup_id}) -> routed to: {route}")

    if route not in VALID_SPECIALISTS:
        raise RuntimeError(f"Unexpected route '{route}'. Expected one of {sorted(VALID_SPECIALISTS)}.")

    spec_id, answer, tools = invoke_foundry_agent(project_client, route, user_prompt)
    print(f"[TRACE] {route} (response_id={spec_id}) tool calls: {tools or 'none'}")
    print("-" * 84)
    print(answer)
    print()


def main() -> None:
    # Specialist replies can contain emoji; the default Windows console code page cannot print them.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="Execute Zava L300 FoundryIQ-Workflow live in Microsoft Foundry")
    parser.add_argument("--prompt", default="", help="Run one custom prompt instead of all 4 official L300 prompts")
    args = parser.parse_args()

    endpoint = os.getenv("endpoint", "").strip() or os.getenv("MICROSOFT_FOUNDRY_PROJECT_ENDPOINT", "").strip()
    if not endpoint:
        print("[ERROR] Set 'endpoint' in parameters.env (or MICROSOFT_FOUNDRY_PROJECT_ENDPOINT in .env).")
        sys.exit(1)

    prompts = [args.prompt] if args.prompt else OFFICIAL_L300_PROMPTS
    with (
        get_credential() as credential,
        AIProjectClient(endpoint=endpoint, credential=credential, allow_preview=True) as project_client,
    ):
        supervisor = project_client.agents.get("Retail-Supervisor-Agent")
        has_handoffs = any(
            tool.type in ("a2a", "a2a_preview")
            for tool in supervisor.versions["latest"].definition.tools or []
        )
        router_name = "Retail-Routing-Classifier-Agent" if has_handoffs else "Retail-Supervisor-Agent"
        print(f"[MODE] Deterministic CLI orchestration using {router_name}; portal handoffs use Retail-Supervisor-Agent directly.")
        for i, p in enumerate(prompts, 1):
            run_single(project_client, p, i, router_name)

    print("Open Microsoft Foundry -> Traces (or Build -> Agents -> Traces) to inspect router and specialist runs.")


if __name__ == "__main__":
    main()
