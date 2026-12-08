"""Enable real Supervisor-Agent delegation in the Foundry Playground.

Preserves the original classifier as Routing-Classifier-Agent for the CLI/YAML flow.
Enables specialist A2A endpoints and creates delegated-user A2A connections without
changing endpoint authorization schemes or granting additional RBAC roles.

Requires requirement.txt dependencies. Run after agents.py --include-supervisor:
    python .\\03_enable_supervisor_handoffs.py
"""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlsplit

import requests
from azure.ai.projects import AIProjectClient
from azure.ai.projects.models import (
    A2AProtocolConfiguration,
    A2AProtocolVersion,
    A2ATool,
    AgentCard,
    AgentCardSkill,
    AgentEndpointConfig,
    PromptAgentDefinition,
    ProtocolConfiguration,
)
from azure.core.exceptions import ResourceNotFoundError

from agents import get_credential, require_env

ARM_API = "2025-10-01-preview"
SUPERVISOR_NAME = "Retail-Supervisor-Agent"
CLASSIFIER_NAME = "Retail-Routing-Classifier-Agent"
HANDOFF_INSTRUCTIONS = Path(__file__).resolve().parent.parent / "agents" / "supervisor-handoff-instructions.txt"
SPECIALISTS = (
    ("Retail-Sales-Associate-Agent", "retail-sales-a2a",
     "Recommend catalog products, paint shades, DIY and interior design supplies."),
    ("Retail-Rewards-Campaign-Agent", "retail-rewards-a2a",
     "Look up customer loyalty tiers and discounts; return grounded rewards JSON."),
    ("Retail-Inventory-Agent", "retail-inventory-a2a",
     "Check stockouts, warehouse/region locations, replenishment policies, and returns affecting inventory planning through Fabric."),
)


def enable_handoffs(project: AIProjectClient, credential, endpoint: str) -> None:
    parsed = urlsplit(endpoint)
    if parsed.scheme != "https" or not parsed.hostname or "/api/projects/" not in parsed.path:
        raise ValueError("Expected the configured Foundry HTTPS project endpoint.")
    account = parsed.hostname.split(".")[0]
    project_name = parsed.path.rstrip("/").rsplit("/", 1)[1]
    subscription = require_env("AZURE_SUBSCRIPTION_ID")
    resource_group = require_env("AZURE_RESOURCE_GROUP")
    project_id = (
        f"/subscriptions/{subscription}/resourceGroups/{resource_group}/providers/"
        f"Microsoft.CognitiveServices/accounts/{account}/projects/{project_name}"
    )
    supervisor = project.agents.get(SUPERVISOR_NAME).versions["latest"]
    if supervisor.definition.kind != "prompt":
        raise ValueError(f"{SUPERVISOR_NAME} must be a prompt agent.")

    try:
        project.agents.get(CLASSIFIER_NAME)
    except ResourceNotFoundError:
        if supervisor.definition.tools:
            raise RuntimeError("Cannot preserve a classifier from a supervisor that already has tools.")
        classifier = project.agents.create_version(
            agent_name=CLASSIFIER_NAME,
            definition=supervisor.definition,
            description="Original label-only router for the deterministic CLI/YAML demo.",
        )
        print(f"[OK] Preserved original router: {classifier.name} v{classifier.version}")

    tools = []
    for agent_name, connection_name, description in SPECIALISTS:
        specialist = project.agents.get(agent_name)
        protocols = specialist.agent_endpoint.protocol_configuration or ProtocolConfiguration()
        protocols.a2a = A2AProtocolConfiguration()
        project.agents.update_details(
            agent_name=agent_name,
            agent_endpoint=AgentEndpointConfig(protocol_configuration=protocols),
            agent_card=AgentCard(
                version="1.0",
                description=f"{agent_name}: {description}",
                skills=[AgentCardSkill(id=connection_name, name=agent_name, description=description)],
            ),
        )
        target = f"{endpoint.rstrip('/')}/agents/{agent_name}/endpoint/protocols/a2a"
        response = requests.put(
            f"https://management.azure.com{project_id}/connections/{connection_name}?api-version={ARM_API}",
            headers={"Authorization": f"Bearer {credential.get_token('https://management.azure.com/.default').token}"},
            json={
                "name": connection_name,
                "type": "Microsoft.MachineLearningServices/workspaces/connections",
                "properties": {
                    "category": "RemoteA2A",
                    "authType": "UserEntraToken",
                    "target": target,
                    "audience": "https://ai.azure.com",
                    "isSharedToAll": True,
                    "metadata": {"ApiType": "Azure"},
                },
            },
            timeout=60,
        )
        response.raise_for_status()
        connection_id = response.json()["id"]
        tools.append(A2ATool(
            a2a_version=A2AProtocolVersion.V1_0,
            project_connection_id=connection_id,
        ))
        print(f"[OK] Incoming A2A enabled: {agent_name}; delegated connection: {connection_name}")

    definition = PromptAgentDefinition(supervisor.definition.as_dict())
    definition.instructions = HANDOFF_INSTRUCTIONS.read_text(encoding="utf-8")
    definition.tools = tools
    version = project.agents.create_version(
        agent_name=SUPERVISOR_NAME,
        definition=definition,
        metadata=supervisor.metadata,
        description="Delegates to Zava Retail specialists through A2A (single and double-barrel chaining).",
    )
    print(f"[OK] {SUPERVISOR_NAME} v{version.version}: {len(tools)} A2A tools")
    print(f"[NEXT] Refresh {SUPERVISOR_NAME} Playground, select the latest version, start a new chat, and test.")
    print("[NOTE] Existing signed-in-user access is preserved. Complete any normal consent prompts; do not bypass them.")


def main() -> None:
    endpoint = require_env("endpoint").rstrip("/")
    with get_credential() as credential, AIProjectClient(
        endpoint=endpoint, credential=credential, allow_preview=True,
    ) as project:
        enable_handoffs(project, credential, endpoint)


if __name__ == "__main__":
    main()
