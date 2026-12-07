"""
02 — Create the Zava Retail Foundry IQ Knowledge Source & Agentic Knowledge Base
(`zava-retail-kb`) on Azure AI Search using Microsoft Entra ID (zero static API keys).

Usage:
    python standard-l300-zava-retail/foundry-iq/src/02_create_zava_foundry_iq_kb.py
"""

import os
from pathlib import Path
import requests
from dotenv import load_dotenv
from azure.identity import AzureCliCredential, DefaultAzureCredential

REPO_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(REPO_ROOT / ".env", override=True)
API_VERSION = "2025-11-01-preview"


def get_credential():
    tenant_id = os.getenv("AZURE_TENANT_ID", "").strip() or None
    try:
        cred = AzureCliCredential(tenant_id=tenant_id)
        cred.get_token("https://management.azure.com/.default")
        return cred
    except Exception:
        return DefaultAzureCredential(
            exclude_visual_studio_code_credential=True,
            exclude_shared_token_cache_credential=True,
        )


def main() -> None:
    search_ep = os.environ["AZURE_SEARCH_SERVICE_ENDPOINT"].rstrip("/")
    openai_ep = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
    chat_deploy = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4.1")
    index_name = os.getenv("ZAVA_SEARCH_INDEX_NAME", "zava-retail-policies")
    ks_name = os.getenv("ZAVA_FOUNDRY_IQ_KS_NAME", "zava-policy-source")
    kb_name = os.getenv("ZAVA_FOUNDRY_IQ_KB_NAME", "zava-retail-kb")

    cred = get_credential()
    token = cred.get_token("https://search.azure.com/.default").token
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    ks_url = f"{search_ep}/knowledgesources('{ks_name}')?api-version={API_VERSION}"
    ks_payload = {
        "name": ks_name,
        "kind": "searchIndex",
        "description": "Zava Retail Holiday Sales policies covering Black Friday returns (ZAVA-RET-001), loyalty & discounts (ZAVA-LOY-002), stockout & inventory rules (ZAVA-INV-003), and AI agent governance (ZAVA-GOV-004).",
        "searchIndexParameters": {
            "searchIndexName": index_name,
            "semanticConfigurationName": "zava-semantic-config",
            "sourceDataFields": [
                {"name": "policy_code"},
                {"name": "title"},
                {"name": "section"},
                {"name": "source_file"},
            ],
        },
    }

    r1 = requests.put(ks_url, headers=headers, json=ks_payload, timeout=30)
    print(f"[Foundry IQ] Knowledge Source '{ks_name}': HTTP {r1.status_code}")
    if r1.status_code not in (200, 201, 204):
        print(r1.text[:400])
        return

    kb_url = f"{search_ep}/knowledgebases('{kb_name}')?api-version={API_VERSION}"
    kb_payload = {
        "name": kb_name,
        "description": "Zava Retail Foundry IQ Agentic Knowledge Base for Holiday Sales multi-agent grounding.",
        "knowledgeSources": [{"name": ks_name}],
        "models": [
            {
                "kind": "azureOpenAI",
                "azureOpenAIParameters": {
                    "resourceUri": openai_ep,
                    "deploymentId": chat_deploy,
                    "modelName": chat_deploy,
                },
            }
        ],
        "outputMode": "extractiveData",
    }
    r2 = requests.put(kb_url, headers=headers, json=kb_payload, timeout=30)
    print(f"[Foundry IQ] Knowledge Base '{kb_name}': HTTP {r2.status_code}")
    if r2.status_code not in (200, 201, 204):
        print(r2.text[:400])


if __name__ == "__main__":
    main()
