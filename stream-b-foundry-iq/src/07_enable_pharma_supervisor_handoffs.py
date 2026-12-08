"""07 — Enable real Pharma-Supervisor-Agent delegation in the Foundry Playground.

Preserves the original label-only classifier as Pharma-Routing-Classifier-Agent for the
CLI/YAML workflow. Enables incoming A2A on Cold-Chain-Agent, GMP-Regulatory-Agent, and
Supply-Allocation-Agent, creates delegated-user A2A connections (UserEntraToken, audience
https://ai.azure.com) without changing endpoint authorization schemes or granting new RBAC
roles, and publishes a new Pharma-Supervisor-Agent version with the three A2A tools.

Requires stream-b-foundry-iq\\src\\requirements.txt dependencies. Run after 05_create_foundry_agents.py:
    cd stream-b-foundry-iq\\src
    python 07_enable_pharma_supervisor_handoffs.py
"""
from __future__ import annotations

import os
import sys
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
from azure.identity import AzureCliCredential, DefaultAzureCredential
from dotenv import load_dotenv

SRC_DIR = Path(__file__).resolve().parent
REPO_ROOT = SRC_DIR.parents[1]
load_dotenv(REPO_ROOT / ".env", override=False)

ARM_API = "2025-10-01-preview"
SUPERVISOR_NAME = "Pharma-Supervisor-Agent"
CLASSIFIER_NAME = "Pharma-Routing-Classifier-Agent"
HANDOFF_INSTRUCTIONS = SRC_DIR.parent / "agents" / "supervisor-handoff-instructions.txt"

SPECIALISTS = (
    (
        "Pharma-Cold-Chain-Agent",
        "pharma-cold-chain-a2a",
        "Classify cold-chain excursions, sensor confidence anomalies, quarantine windows, and carrier probation (SOP-CC-001, SOP-SC-022).",
    ),
    (
        "Pharma-GMP-Regulatory-Agent",
        "pharma-gmp-regulatory-a2a",
        "Evaluate batch QA status, QP release gates, CAPA yield thresholds, and NRA versus ERA regulatory deadlines (SOP-QA-014, SOP-REG-009, SOP-IT-031).",
    ),
    (
        "Pharma-Supply-Allocation-Agent",
        "pharma-supply-allocation-a2a",
        "Plan Tier-1 hospital 12-hour SLA replenishment, alternate Released batches, qualified carriers, and hub overflow rerouting (SOP-SC-022).",
    ),
)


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
        raise RuntimeError(f"Missing required environment variable '{name}' in .env.")
    return val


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
            raise RuntimeError(
                f"Cannot preserve a classifier from {SUPERVISOR_NAME} when it already has tools."
            )
        classifier = project.agents.create_version(
            agent_name=CLASSIFIER_NAME,
            definition=supervisor.definition,
            description="Original label-only Contoso Pharma router for the deterministic CLI/YAML demo.",
        )
        print(f"[OK] Preserved original router: {classifier.name} v{classifier.version}")

    tools = []
    arm_token = credential.get_token("https://management.azure.com/.default").token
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
            headers={"Authorization": f"Bearer {arm_token}"},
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
        tools.append(
            A2ATool(
                a2a_version=A2AProtocolVersion.V1_0,
                project_connection_id=connection_id,
            )
        )
        print(f"[OK] Incoming A2A enabled: {agent_name}; delegated connection: {connection_name}")

    definition = PromptAgentDefinition(supervisor.definition.as_dict())
    definition.instructions = HANDOFF_INSTRUCTIONS.read_text(encoding="utf-8")
    definition.tools = tools
    version = project.agents.create_version(
        agent_name=SUPERVISOR_NAME,
        definition=definition,
        metadata=supervisor.metadata,
        description="Delegates to one Contoso Pharma specialist through A2A and returns the specialist answer verbatim.",
    )
    print(f"[OK] {SUPERVISOR_NAME} v{version.version}: {len(tools)} A2A tools")
    print(f"[NEXT] Refresh {SUPERVISOR_NAME} Playground, select the latest version, start a new chat, and test.")
    print("[NOTE] Existing signed-in-user access is preserved. Complete any normal consent prompts; do not bypass them.")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    endpoint = require_env("MICROSOFT_FOUNDRY_PROJECT_ENDPOINT").rstrip("/")
    with get_credential() as credential, AIProjectClient(
        endpoint=endpoint, credential=credential, allow_preview=True,
    ) as project:
        enable_handoffs(project, credential, endpoint)


if __name__ == "__main__":
    main()
