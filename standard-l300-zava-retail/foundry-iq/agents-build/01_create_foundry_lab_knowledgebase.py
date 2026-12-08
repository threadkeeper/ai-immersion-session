"""
01 — Create the Lab 2 Exercise 3 Foundry IQ knowledge base `foundry-lab-knowledgebase`
from three knowledge sources, using Microsoft Entra ID only (zero keys):

    1. customer-loyalty-data  (Joe -> Platinum -> 32.40%)   Blob container OR OneLake folder
    2. product-catalog        (68 Zava items)                Azure AI Search index
    3. return-policy          (Zava Black Friday Return)     Microsoft OneLake -> Retail_Lakehouse

Why this script exists: the portal wizard (Build -> Knowledge) is the lab's click-path; this is the
same result as repeatable code, and it covers tenants where the storage account is not reachable
from Azure AI Search / your machine (publicNetworkAccess = Disabled).

OneLake notes (verified against Microsoft Learn, indexed OneLake knowledge source):
  - The Search service managed identity needs at least Contributor on the Fabric workspace.
  - The OneLake indexer stops at the first unsupported file type, so each source is scoped to its own
    Lakehouse subfolder (Files/customerloyalty, Files/returnpolicy) instead of the whole Lakehouse
    where retail_ontology_package.iq and the .whl would break indexing.

Usage:
    az login
    python 01_create_foundry_lab_knowledgebase.py                       # loyalty via OneLake (default)
    python 01_create_foundry_lab_knowledgebase.py --loyalty-source blob # loyalty via Blob (guide default)
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path

import requests
from dotenv import load_dotenv

SCRIPT_DIR = Path(__file__).resolve().parent
FOUNDRY_DIR = SCRIPT_DIR.parent
REPO_ROOT = FOUNDRY_DIR.parents[1]
load_dotenv(REPO_ROOT / ".env", override=False)

API_VERSION = "2026-11-01-preview"
LOYALTY_DIR = FOUNDRY_DIR / "data" / "customerloyalty"
POLICY_DOCX = FOUNDRY_DIR / "data" / "policies" / "Zava Black Friday Return Policy.docx"
KB_NAME = "foundry-lab-knowledgebase"


def az_token(resource: str) -> str:
    az = shutil.which("az") or shutil.which("az.cmd")
    cmd = [az, "account", "get-access-token", "--resource", resource, "--query", "accessToken", "-o", "tsv"]
    tenant = os.getenv("AZURE_TENANT_ID", "").strip()
    if tenant:
        cmd += ["--tenant", tenant]
    return subprocess.check_output(cmd, text=True).strip()


def fabric_get(path: str, token: str) -> dict:
    req = urllib.request.Request(f"https://api.fabric.microsoft.com/v1{path}", headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode())


def resolve_fabric_ids(token: str) -> tuple[str, str]:
    ws_name = os.getenv("ZAVA_FABRIC_WORKSPACE_NAME", "ws-zava-retail-fabric-iq")
    lh_name = os.getenv("ZAVA_FABRIC_LAKEHOUSE_NAME", "Retail_Lakehouse")
    ws = next(w for w in fabric_get("/workspaces", token)["value"] if w["displayName"] == ws_name)
    lh = next(i for i in fabric_get(f"/workspaces/{ws['id']}/items", token)["value"]
              if i["type"] == "Lakehouse" and i["displayName"] == lh_name)
    return ws["id"], lh["id"]


def onelake_upload(ws_id: str, lh_id: str, folder: str, file_path: Path, token: str) -> None:
    data = file_path.read_bytes()
    url = f"https://onelake.dfs.fabric.microsoft.com/{ws_id}/{lh_id}/Files/{folder}/{urllib.parse.quote(file_path.name)}"
    headers = {"Authorization": f"Bearer {token}"}
    for suffix, method, body in (
        ("?resource=file", "PUT", None),
        ("?action=append&position=0", "PATCH", data),
        (f"?action=flush&position={len(data)}", "PATCH", None),
    ):
        req = urllib.request.Request(
            url + suffix, data=body, method=method,
            headers={**headers, "Content-Length": str(len(body) if body else 0)},
        )
        urllib.request.urlopen(req, timeout=60).close()
    print(f"[OneLake] Uploaded Files/{folder}/{file_path.name} ({len(data):,} bytes)")


def put(url: str, token: str, body: dict) -> requests.Response:
    return requests.put(
        url, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"}, json=body, timeout=60
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--loyalty-source", choices=["onelake", "blob"], default="onelake")
    parser.add_argument("--skip-upload", action="store_true")
    args = parser.parse_args()

    search_ep = os.environ["AZURE_SEARCH_SERVICE_ENDPOINT"].rstrip("/")
    openai_ep = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
    chat_deploy = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4.1")
    embed_deploy = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-large")

    fabric_token = az_token("https://api.fabric.microsoft.com")
    ws_id, lh_id = resolve_fabric_ids(fabric_token)
    print(f"[Fabric] workspace={ws_id} lakehouse={lh_id}")

    if not args.skip_upload:
        storage_token = az_token("https://storage.azure.com")
        if args.loyalty_source == "onelake":
            for fp in sorted(LOYALTY_DIR.iterdir()):
                if fp.is_file():
                    onelake_upload(ws_id, lh_id, "customerloyalty", fp, storage_token)
        onelake_upload(ws_id, lh_id, "returnpolicy", POLICY_DOCX, storage_token)

    search_token = az_token("https://search.azure.com")
    base = f"{search_ep}"
    embedding = {
        "kind": "azureOpenAI",
        "azureOpenAIParameters": {"resourceUri": openai_ep, "deploymentId": embed_deploy, "modelName": embed_deploy},
    }

    def onelake_source(name: str, folder: str, description: str) -> dict:
        return {
            "name": name,
            "kind": "indexedOneLake",
            "description": description,
            "indexedOneLakeParameters": {
                "fabricWorkspaceId": ws_id,
                "lakehouseId": lh_id,
                "targetPath": folder,
                "ingestionParameters": {
                    "contentExtractionMode": "minimal",
                    "disableImageVerbalization": True,
                    "embeddingModel": embedding,
                },
            },
        }

    sources: list[dict] = []
    if args.loyalty_source == "onelake":
        sources.append(onelake_source(
            "customer-loyalty-data", "customerloyalty",
            "Zava Rewards loyalty tiers and member profiles (Joe: Platinum, 32.40% Black Friday discount)."))
    else:
        account = os.environ["AZURE_STORAGE_ACCOUNT_NAME"]
        sub = os.environ["AZURE_SUBSCRIPTION_ID"]
        rg = os.environ["AZURE_RESOURCE_GROUP"]
        sources.append({
            "name": "customer-loyalty-data",
            "kind": "azureBlob",
            "description": "Zava Rewards loyalty tiers and member profiles (Joe: Platinum, 32.40%).",
            "azureBlobParameters": {
                "connectionString": f"ResourceId=/subscriptions/{sub}/resourceGroups/{rg}/providers/Microsoft.Storage/storageAccounts/{account};",
                "containerName": "customerloyalty",
                "ingestionParameters": {
                    "contentExtractionMode": "minimal",
                    "disableImageVerbalization": True,
                    "embeddingModel": embedding,
                },
            },
        })
    sources.append({
        "name": "product-catalog",
        "kind": "searchIndex",
        "description": "Zava Retail product catalog: 68 items across paint, supplies, tools, lighting and more.",
        "searchIndexParameters": {
            "searchIndexName": "product-catalog-index",
            "semanticConfigurationName": "product-catalog",
            "sourceDataFields": [{"name": n} for n in (
                "ProductId", "ProductName", "Category", "Subcategory", "Brand",
                "ProductDescription", "FormattedPriceWithDollarSign")],
        },
    })
    sources.append(onelake_source(
        "return-policy", "returnpolicy", "Zava Black Friday & Holiday Return Policy (ZAVA-RET-001)."))

    for ks in sources:
        r = put(f"{base}/knowledgesources('{ks['name']}')?api-version={API_VERSION}", search_token, ks)
        print(f"[Foundry IQ] Knowledge source '{ks['name']}' ({ks['kind']}): HTTP {r.status_code}")
        if r.status_code not in (200, 201, 204):
            print(r.text[:700])
            raise SystemExit(1)

    kb = {
        "name": KB_NAME,
        "description": "Zava Retail L300 Foundry IQ knowledge base: loyalty, product catalog and return policy.",
        "knowledgeSources": [{"name": ks["name"]} for ks in sources],
        "models": [{
            "kind": "azureOpenAI",
            "azureOpenAIParameters": {"resourceUri": openai_ep, "deploymentId": chat_deploy, "modelName": chat_deploy},
        }],
        "retrievalReasoningEffort": {"kind": "low"},
        "outputMode": "extractiveData",
    }
    r = put(f"{base}/knowledgebases('{KB_NAME}')?api-version={API_VERSION}", search_token, kb)
    print(f"[Foundry IQ] Knowledge base '{KB_NAME}': HTTP {r.status_code}")
    if r.status_code not in (200, 201, 204):
        print(r.text[:900])
        raise SystemExit(1)

    print("\n[Foundry IQ] Waiting for OneLake knowledge sources to finish their first sync (up to 8 min)...")
    deadline = time.time() + 480
    pending = [ks["name"] for ks in sources if ks["kind"] == "indexedOneLake"]
    while pending and time.time() < deadline:
        for name in list(pending):
            st = requests.get(
                f"{base}/knowledgesources('{name}')/status?api-version={API_VERSION}",
                headers={"Authorization": f"Bearer {search_token}"}, timeout=60,
            ).json()
            last = st.get("lastSynchronizationState") or {}
            cur = st.get("currentSynchronizationState")
            print(f"  {name}: status={st.get('synchronizationStatus')} processed={last.get('itemsUpdatesProcessed')} "
                  f"failed={last.get('itemsUpdatesFailed')} current={'running' if cur else 'idle'}")
            if last.get("endTime"):
                pending.remove(name)
        if pending:
            time.sleep(20)
    print("[DONE] Open Foundry -> Build -> Knowledge to see foundry-lab-knowledgebase.")


if __name__ == "__main__":
    main()
