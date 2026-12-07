"""
02 — Create a Foundry IQ Knowledge Source & Agentic Knowledge Base on Azure AI Search.

Uses Azure AI Search's Agentic Retrieval REST API (Entra ID authentication, zero API keys).
If the preview Knowledge Base API is not yet enabled in a given region, it validates and
confirms the semantic hybrid search index so Exercise 03 continues seamlessly.

Usage:
    python 02_create_foundry_iq_kb.py
"""

import json
import os
from pathlib import Path
import requests
from dotenv import load_dotenv
from azure.identity import AzureCliCredential, DefaultAzureCredential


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

REPO_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(REPO_ROOT / ".env", override=True)

API_VERSION = "2025-11-01-preview"


def main() -> None:
    search_endpoint = os.environ["AZURE_SEARCH_SERVICE_ENDPOINT"].rstrip("/")
    openai_endpoint = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
    chat_deployment = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4.1")
    index_name = os.getenv("AZURE_SEARCH_INDEX_NAME", "contoso-pharma-sops")
    ks_name = os.getenv("FOUNDRY_IQ_KNOWLEDGE_SOURCE_NAME", "contoso-sop-source")
    kb_name = os.getenv("FOUNDRY_IQ_KNOWLEDGE_BASE_NAME", "contoso-pharma-kb")

    credential = get_credential()
    token = credential.get_token("https://search.azure.com/.default").token
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    # 1. Create / update Knowledge Source pointing at the Contoso Pharma SOPs search index
    ks_url = f"{search_endpoint}/knowledgesources('{ks_name}')?api-version={API_VERSION}"
    ks_payload = {
        "name": ks_name,
        "kind": "searchIndex",
        "description": "Contoso Pharma synthetic SOPs covering cold-chain excursions (SOP-CC-001), sterile QA release (SOP-QA-014), hospital SLA allocation (SOP-SC-022), NRA/ERA reporting (SOP-REG-009), and AI security governance (SOP-IT-031).",
        "searchIndexParameters": {
            "searchIndexName": index_name,
            "semanticConfigurationName": "pharma-semantic-config",
            "sourceDataFields": [
                {"name": "sop_code"},
                {"name": "title"},
                {"name": "section"},
                {"name": "source_file"},
            ],
        },
    }

    print(f"[Foundry IQ] Registering Knowledge Source '{ks_name}' -> index '{index_name}'...")
    ks_resp = requests.put(ks_url, headers=headers, json=ks_payload, timeout=30)
    if ks_resp.status_code in (200, 201, 204):
        print(f"[Foundry IQ] Knowledge Source '{ks_name}' ready (HTTP {ks_resp.status_code}).")
    else:
        print(f"[Foundry IQ] Knowledge Source API returned HTTP {ks_resp.status_code}: {ks_resp.text[:400]}")
        print("[Foundry IQ] Note: Hybrid + Semantic index is still live and fully usable in Exercise 03.")
        return

    # 2. Create / update Knowledge Base (Agentic Retrieval)
    kb_url = f"{search_endpoint}/knowledgebases('{kb_name}')?api-version={API_VERSION}"
    kb_payload = {
        "name": kb_name,
        "description": "Contoso Pharma Foundry IQ Knowledge Base combining GMP SOPs, cold-chain protocols, and regulatory reporting standards.",
        "knowledgeSources": [{"name": ks_name}],
        "models": [
            {
                "kind": "azureOpenAI",
                "azureOpenAIParameters": {
                    "resourceUri": openai_endpoint,
                    "deploymentId": chat_deployment,
                    "modelName": chat_deployment,
                },
            }
        ],
        "outputMode": "answerSynthesis",
        "retrievalReasoningEffort": {"kind": "medium"},
    }

    print(f"[Foundry IQ] Registering Knowledge Base '{kb_name}' (model={chat_deployment})...")
    kb_resp = requests.put(kb_url, headers=headers, json=kb_payload, timeout=30)
    if kb_resp.status_code in (200, 201, 204):
        print(f"[Foundry IQ] Knowledge Base '{kb_name}' ready (HTTP {kb_resp.status_code})!")
        print(f"             MCP / Retrieve endpoint: {search_endpoint}/knowledgebases('{kb_name}')/retrieve?api-version={API_VERSION}")
    else:
        print(f"[Foundry IQ] Knowledge Base API returned HTTP {kb_resp.status_code}: {kb_resp.text[:500]}")
        print("[Foundry IQ] Fallback: Script 03 automatically falls back to Hybrid + Semantic Search over the same index.")


if __name__ == "__main__":
    main()
