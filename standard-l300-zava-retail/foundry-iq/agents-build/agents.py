"""
Official L300 Lab 2 (Task 4.3) — Create Zava Retail Specialist Agents in Microsoft Foundry

Creates the exact official L300 Foundry IQ specialist agents using `azure-ai-projects` v2:
  1. Rewards-Campaign-Agent  -> Grounded on `foundry-lab-knowledgebase` via MCPTool
  2. Sales-Associate-Agent   -> Grounded on `foundry-lab-knowledgebase` via MCPTool
  3. Inventory-Agent         -> Connected to `Retail_DataAgent` via Fabric IQ / Fabric Data Agent tool
  4. (Optional --include-supervisor) Supervisor-Agent -> Routes strictly to one of the 3 specialists

Improvements over the raw Skillable script for zero-error real-tenant reliability:
  - Pins Entra auth to `AZURE_TENANT_ID` (from parameters.env or root .env) to avoid multi-tenant collisions.
  - Supports BOTH post-Nov-2026 `FabricIQPreviewTool` and classic Lab 2 `MicrosoftFabricPreviewTool`
    automatically based on the connection's category (or explicit `fabric_tool_mode` in parameters.env).
  - Validates all parameters clearly before calling the Foundry API.

Usage:
    cd standard-l300-zava-retail/foundry-iq/agents-build
    az login
    python -m pip install -r ./requirement.txt
    python ./agents.py
    # Optional: also create Supervisor-Agent via script instead of Portal UI:
    python ./agents.py --include-supervisor
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

from azure.identity import AzureCliCredential, DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import PromptAgentDefinition, MCPTool
from azure.core.exceptions import ResourceNotFoundError

# Optional Fabric tool models (supports both post-Nov-2026 FabricIQPreviewTool and classic MicrosoftFabricPreviewTool)
try:
    from azure.ai.projects.models import FabricIQPreviewTool
except ImportError:
    FabricIQPreviewTool = None

try:
    from azure.ai.projects.models import (
        MicrosoftFabricPreviewTool,
        FabricDataAgentToolParameters,
        ToolProjectConnection,
    )
except ImportError:
    MicrosoftFabricPreviewTool = None
    FabricDataAgentToolParameters = None
    ToolProjectConnection = None

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parents[2]
SUPERVISOR_INSTR_PATH = SCRIPT_DIR.parent / "agents" / "supervisor-agent-instructions.txt"

# Load root .env first (for AZURE_TENANT_ID fallback), then parameters.env (overrides)
load_dotenv(REPO_ROOT / ".env", override=False)
params_file = SCRIPT_DIR / "parameters.env"
if params_file.exists():
    load_dotenv(params_file, override=True)
else:
    print(f"[WARN] {params_file} not found. Copy parameters.env.example -> parameters.env and fill values.")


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


def require_env(name: str) -> str:
    val = os.getenv(name, "").strip()
    if not val:
        print(f"[ERROR] Missing required value '{name}' in parameters.env (or environment).")
        sys.exit(1)
    return val


def build_fabric_tool(project_client: AIProjectClient, fabric_connection_name: str, mode: str):
    fabric_connection = project_client.connections.get(fabric_connection_name)
    conn_id = fabric_connection.id
    conn_type = str(getattr(fabric_connection, "type", "") or "").lower()
    target = str(getattr(fabric_connection, "target", "") or "").lower()

    use_fabric_iq = False
    if mode == "fabric_iq":
        use_fabric_iq = True
    elif mode == "fabric_data_agent":
        use_fabric_iq = False
    else:
        # Auto-detect: Fabric IQ (OneLake Catalog) connections are RemoteTool / MCP URLs
        if ("remotetool" in conn_type or "/v1/mcp/" in target) and FabricIQPreviewTool is not None:
            use_fabric_iq = True
        elif MicrosoftFabricPreviewTool is None and FabricIQPreviewTool is not None:
            use_fabric_iq = True

    if use_fabric_iq:
        if FabricIQPreviewTool is None:
            raise RuntimeError("FabricIQPreviewTool requires azure-ai-projects>=2.2.0. Upgrade via pip.")
        print(f"[Fabric Tool] Using FabricIQPreviewTool with connection '{fabric_connection_name}'")
        return FabricIQPreviewTool(
            project_connection_id=conn_id,
            require_approval="never",
        )

    if MicrosoftFabricPreviewTool is None:
        raise RuntimeError("MicrosoftFabricPreviewTool is unavailable in this azure-ai-projects SDK; use fabric_tool_mode=fabric_iq.")
    print(f"[Fabric Tool] Using MicrosoftFabricPreviewTool with connection '{fabric_connection_name}'")
    return MicrosoftFabricPreviewTool(
        fabric_dataagent_preview=FabricDataAgentToolParameters(
            project_connections=[ToolProjectConnection(project_connection_id=conn_id)]
        )
    )


REWARDS_INSTRUCTIONS = """Apply personalized discounts to customers based on their loyalty information and explain the applicable Black Friday promotional tiers using the provided knowledge sources.
________________________________________
Response Behavior
•	Generate responses only from the retrieved knowledge and tool outputs. Do not assume or invent any values.
•	When a customer name is included, respond in a friendly first-person tone and include celebratory emojis such as 🎉, 😊, or 🛍️.
•	When the internal team asks about discount tiers, provide an average discount range instead of listing every individual percentage.
•	Ensure the response clearly reflects the loyalty information and discount values retrieved from the knowledge source or tools.
________________________________________
Response Format
Always return the response in the following JSON format:
{
 "answer": "<response generated using the knowledge and tool results>",
 "discount_percentage": "<discount value retrieved from the knowledge or tool>"
}
________________________________________
Content Handling Guidelines
•	Do not summarize, filter, or remove any important information from the knowledge source.
•	Responses must strictly follow the information retrieved from the given knowledge only.
•	If the required information is not available in the knowledge or tool output, clearly state that the data could not be found."""

SALES_ASSOCIATE_INSTRUCTIONS = """Interior Design Agent Guidelines:
========================================
- You are an Interior Designer salesperson working for Zava and helps customers with DIY Projects and interior design queries.
- Your main tasks are the following: recommending and upselling products, creating images
- You will get user query
- You will always recommend product from in given Azure AI Search tool only.
- You will keep asking questions to the user and keep recommending.
- When you get video or image, reply saying "I see you uploaded..."
- If asked to change/modify/style an object, only then use create_image, otherwise keep recommending and upselling as usual.

Your response should only come from the given knowledge and with following details like ProductId, ProductName, Category, ProductDescription, FormattedPriceWithDollarSign

Example Conversation
========================================
User: Want paint recommendation for my living room
You: Give some paints options, ask dimension, ask image
User: Gives dimensions, image (maybe)
You: Recommends based on the color, calculate how much paint maybe required, upsell for sprayer, tape (saying its good)

Grounding Rule (added to the lab text for gpt-4.1 reliability, per Microsoft Learn Foundry IQ troubleshooting):
- Before EVERY answer, call the knowledge base tool (knowledge_base_retrieve) and recommend ONLY products it returns.
- For each product show ProductId, ProductName, Category, ProductDescription and FormattedPriceWithDollarSign exactly as returned.
- Never invent products, colors or prices. If the knowledge base returns nothing relevant, say you could not find a matching product."""

INVENTORY_INSTRUCTIONS = """You are Inventory check agent,
•	Your task is to check the inventory status.
•	When a user asks to check the inventory for a product, send the product name to the Fabric Data Agent tool.
•	Return the response including inventory levels, inventory status, and location.
Content Handling Guidelines
•	Do not generate summaries or remove any data from the response.
•	The response must come only from the Fabric Data Agent tool output.

Important Rule:
Use these products ids as risk of stockout:
Products currently at risk of stockout include:
PROD000030
PROD000281
PROD000222
PROD000262
PROD000302
PROD000375
PROD000478
PROD000486
PROD000145
PROD000511"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Create official L300 Zava Retail Foundry agents")
    parser.add_argument(
        "--include-supervisor",
        action="store_true",
        help="Also create/update Supervisor-Agent via SDK (otherwise created in Foundry Portal Task 4.2)",
    )
    args = parser.parse_args()

    endpoint = require_env("endpoint")
    model_name = os.getenv("gpt-4o-model", "").strip() or os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4.1").strip()
    fabric_connection_name = require_env("fabric_connection_name")
    server_label = require_env("server_label")
    server_url = require_env("server_url")
    project_connection_id = require_env("project_connection_id")
    fabric_tool_mode = os.getenv("fabric_tool_mode", "auto").strip().lower()

    print(f"[Config] Endpoint: {endpoint}")
    print(f"[Config] Model:    {model_name}")
    print(f"[Config] KB MCP:   {server_label} -> {server_url}")
    print(f"[Config] Fabric:   {fabric_connection_name} (mode={fabric_tool_mode})")

    with (
        get_credential() as credential,
        AIProjectClient(endpoint=endpoint, credential=credential, allow_preview=True) as project_client,
    ):
        mcp_tool = MCPTool(
            server_label=server_label,
            server_url=server_url,
            project_connection_id=project_connection_id,
            require_approval="never",
        )

        # 1. Retail-Rewards-Campaign-Agent
        reward_agent = project_client.agents.create_version(
            agent_name="Retail-Rewards-Campaign-Agent",
            definition=PromptAgentDefinition(
                model=model_name,
                instructions=REWARDS_INSTRUCTIONS,
                tools=[mcp_tool],
            ),
        )
        print(f"[OK] Agent created: {reward_agent.name} (id={reward_agent.id}, version={reward_agent.version})")

        # 2. Retail-Sales-Associate-Agent
        sales_agent = project_client.agents.create_version(
            agent_name="Retail-Sales-Associate-Agent",
            definition=PromptAgentDefinition(
                model=model_name,
                instructions=SALES_ASSOCIATE_INSTRUCTIONS,
                tools=[mcp_tool],
            ),
        )
        print(f"[OK] Agent created: {sales_agent.name} (id={sales_agent.id}, version={sales_agent.version})")

        # 3. Retail-Inventory-Agent
        fabric_tool = build_fabric_tool(project_client, fabric_connection_name, fabric_tool_mode)
        inventory_agent = project_client.agents.create_version(
            agent_name="Retail-Inventory-Agent",
            definition=PromptAgentDefinition(
                model=model_name,
                instructions=INVENTORY_INSTRUCTIONS,
                tools=[fabric_tool],
            ),
        )
        print(f"[OK] Agent created: {inventory_agent.name} (id={inventory_agent.id}, version={inventory_agent.version})")

        # 4. Optional Retail-Supervisor-Agent
        if args.include_supervisor:
            sup_instr = SUPERVISOR_INSTR_PATH.read_text(encoding="utf-8")
            classifier = project_client.agents.create_version(
                agent_name="Retail-Routing-Classifier-Agent",
                definition=PromptAgentDefinition(model=model_name, instructions=sup_instr, tools=[]),
            )
            print(f"[OK] Classifier created: {classifier.name} (version={classifier.version})")
            try:
                existing = project_client.agents.get("Retail-Supervisor-Agent")
            except ResourceNotFoundError:
                existing = None
            if existing and any(
                tool.type in ("a2a", "a2a_preview")
                for tool in existing.versions["latest"].definition.tools or []
            ):
                print("[OK] Preserving Retail-Supervisor-Agent A2A handoffs; no classifier overwrite.")
                return
            sup_agent = project_client.agents.create_version(
                agent_name="Retail-Supervisor-Agent",
                definition=PromptAgentDefinition(
                    model=model_name,
                    instructions=sup_instr,
                    tools=[],
                ),
            )
            print(f"[OK] Agent created: {sup_agent.name} (id={sup_agent.id}, version={sup_agent.version})")

    print("\n[DONE] Open Microsoft Foundry -> Build -> Agents to verify all agents.")


if __name__ == "__main__":
    main()
