"""
00 — Pre-Provision Zava Retail L300 Lab 2 (Foundry IQ) Prerequisite Data Assets

Replaces the Skillable VM's hidden pre-provisioned backend in one zero-key Entra ID command:
  1. Creates Azure Blob container `customerloyalty` and uploads:
       - customer-loyalty-data.txt  (Joe -> Platinum -> 32.40% Black Friday Discount)
       - Zava-Rewards-Program-and-Profiles.md (4 loyalty tiers + 10 member profiles)
  2. Creates Azure Blob container `returnpolicy` and uploads clean unencrypted
       - Zava Black Friday Return Policy.docx (optional mirror of Lakehouse OneLake file)
  3. Creates Azure AI Search index `product-catalog-index` with semantic configuration
     `product-catalog` and indexes all 68 Zava Retail items from `data/catalog/product-catalog.json`
     (12 living-room/interior/exterior paints, 8 paint supplies, tools, lighting, smart home, etc.).

Works cleanly on zero-key (`disableLocalAuth: true`, `allowSharedKeyAccess: false`) Azure tenants!

Usage:
    python standard-l300-zava-retail/foundry-iq/agents-build/00_setup_zava_foundry_prereqs.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from azure.identity import AzureCliCredential, DefaultAzureCredential
from azure.storage.blob import BlobServiceClient
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SearchFieldDataType,
    SimpleField,
    SearchableField,
    SemanticConfiguration,
    SemanticField,
    SemanticPrioritizedFields,
    SemanticSearch,
)

SCRIPT_DIR = Path(__file__).resolve().parent
FOUNDRY_DIR = SCRIPT_DIR.parent
REPO_ROOT = FOUNDRY_DIR.parents[1]

load_dotenv(REPO_ROOT / ".env", override=False)
if (SCRIPT_DIR / "parameters.env").exists():
    load_dotenv(SCRIPT_DIR / "parameters.env", override=True)

LOYALTY_DIR = FOUNDRY_DIR / "data" / "customerloyalty"
POLICY_DOCX = FOUNDRY_DIR / "data" / "policies" / "Zava Black Friday Return Policy.docx"
CATALOG_JSON = FOUNDRY_DIR / "data" / "catalog" / "product-catalog.json"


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


def upload_blob_sources(credential) -> None:
    account = os.getenv("AZURE_STORAGE_ACCOUNT_NAME", "").strip()
    if not account:
        print("[ERROR] AZURE_STORAGE_ACCOUNT_NAME is not set in .env or environment.")
        sys.exit(1)

    svc = BlobServiceClient(account_url=f"https://{account}.blob.core.windows.net", credential=credential)

    # 1. customerloyalty container (Task 3.1 Knowledge Source #1: customer-loyalty-data)
    cc_loyalty = svc.get_container_client("customerloyalty")
    try:
        cc_loyalty.create_container()
        print("[Blob] Created container 'customerloyalty'")
    except Exception:
        print("[Blob] Container 'customerloyalty' ready")

    for fp in sorted(LOYALTY_DIR.iterdir()):
        if fp.is_file():
            cc_loyalty.upload_blob(name=fp.name, data=fp.read_bytes(), overwrite=True)
            print(f"[Blob] Uploaded customerloyalty/{fp.name} ({fp.stat().st_size} bytes)")

    # 2. returnpolicy container (optional mirror of Lakehouse OneLake file)
    if POLICY_DOCX.exists():
        cc_ret = svc.get_container_client("returnpolicy")
        try:
            cc_ret.create_container()
        except Exception:
            pass
        cc_ret.upload_blob(name=POLICY_DOCX.name, data=POLICY_DOCX.read_bytes(), overwrite=True)
        print(f"[Blob] Uploaded returnpolicy/{POLICY_DOCX.name} ({POLICY_DOCX.stat().st_size} bytes)")


def create_and_populate_product_catalog_index(credential) -> None:
    search_ep = os.getenv("AZURE_SEARCH_SERVICE_ENDPOINT", "").strip().rstrip("/")
    if not search_ep:
        print("[ERROR] AZURE_SEARCH_SERVICE_ENDPOINT is not set in .env or environment.")
        sys.exit(1)

    index_name = os.getenv("ZAVA_CATALOG_INDEX_NAME", "product-catalog-index").strip()
    semantic_cfg = "product-catalog"

    idx_client = SearchIndexClient(endpoint=search_ep, credential=credential)
    index = SearchIndex(
        name=index_name,
        fields=[
            SimpleField(name="id", type=SearchFieldDataType.String, key=True, filterable=True, sortable=True),
            SearchableField(name="ProductId", type=SearchFieldDataType.String, filterable=True, sortable=True),
            SearchableField(name="ProductName", type=SearchFieldDataType.String, filterable=True, sortable=True),
            SearchableField(name="Category", type=SearchFieldDataType.String, filterable=True, sortable=True),
            SearchableField(name="Subcategory", type=SearchFieldDataType.String, filterable=True),
            SearchableField(name="Brand", type=SearchFieldDataType.String, filterable=True),
            SearchableField(name="ProductDescription", type=SearchFieldDataType.String),
            SearchableField(name="FormattedPriceWithDollarSign", type=SearchFieldDataType.String, filterable=True),
        ],
        semantic_search=SemanticSearch(
            default_configuration_name=semantic_cfg,
            configurations=[
                SemanticConfiguration(
                    name=semantic_cfg,
                    prioritized_fields=SemanticPrioritizedFields(
                        title_field=SemanticField(field_name="ProductName"),
                        content_fields=[
                            SemanticField(field_name="ProductDescription"),
                            SemanticField(field_name="ProductName"),
                            SemanticField(field_name="Category"),
                        ],
                        keywords_fields=[
                            SemanticField(field_name="ProductId"),
                            SemanticField(field_name="Brand"),
                            SemanticField(field_name="Subcategory"),
                        ],
                    ),
                )
            ],
        ),
    )
    idx_client.create_or_update_index(index)
    print(f"[Search] Created/updated index '{index_name}' with semantic config '{semantic_cfg}'")

    docs = json.loads(CATALOG_JSON.read_text(encoding="utf-8"))
    sc = SearchClient(endpoint=search_ep, index_name=index_name, credential=credential)
    result = sc.upload_documents(documents=docs)
    succeeded = sum(1 for r in result if r.succeeded)
    print(f"[Search] Indexed {succeeded}/{len(docs)} products into '{index_name}'")

    # Quick smoke verification query matching Task 5.3 Prompt 1 (living room paint shades)
    sample_hits = list(sc.search(search_text="living room paint shades", top=3))
    print(f"[Verify] Smoke search 'living room paint shades' returned {len(sample_hits)} hits:")
    for h in sample_hits:
        print(f"         - {h['ProductId']}: {h['ProductName']} ({h['FormattedPriceWithDollarSign']})")


def main() -> None:
    print("=" * 76)
    print("  Zava Retail L300 (Lab 2) — Foundry IQ Prerequisite Data Setup (Zero-Key)")
    print("=" * 76)
    cred = get_credential()
    upload_blob_sources(cred)
    create_and_populate_product_catalog_index(cred)
    print("\n[DONE] Lab 2 prerequisites ready! Next: Open ai.azure.com -> Build -> Knowledge")
    print("       and create 'foundry-lab-knowledgebase' with:")
    print("         1. customer-loyalty-data  (Blob container: customerloyalty)")
    print("         2. product-catalog        (AI Search index: product-catalog-index)")
    print("         3. return-policy          (OneLake: Retail_Lakehouse)")


if __name__ == "__main__":
    main()
