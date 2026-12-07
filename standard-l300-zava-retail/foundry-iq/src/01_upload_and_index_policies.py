"""
01 — Upload Zava Retail Holiday Policies to Azure Blob Storage and build a Hybrid + Semantic
Azure AI Search index (`zava-retail-policies`) using Microsoft Entra ID (zero static API keys).

Usage:
    python standard-l300-zava-retail/foundry-iq/src/01_upload_and_index_policies.py
"""

import argparse
import os
import re
from pathlib import Path
from dotenv import load_dotenv
from azure.identity import AzureCliCredential, DefaultAzureCredential, get_bearer_token_provider
from azure.storage.blob import BlobServiceClient
from azure.search.documents import SearchClient
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SearchIndex,
    SearchField,
    SearchFieldDataType,
    SimpleField,
    SearchableField,
    VectorSearch,
    HnswAlgorithmConfiguration,
    VectorSearchProfile,
    SemanticConfiguration,
    SemanticField,
    SemanticPrioritizedFields,
    SemanticSearch,
)
from openai import AzureOpenAI

REPO_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(REPO_ROOT / ".env", override=True)
POLICY_DIR = Path(__file__).resolve().parents[1] / "data" / "policies"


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


def chunk_markdown(file_path: Path) -> list[dict]:
    text = file_path.read_text(encoding="utf-8")
    m = re.search(r"Policy ID:\*\*\s*([A-Z0-9-]+)", text)
    policy_code = m.group(1) if m else file_path.stem.upper()
    title_line = text.splitlines()[0].lstrip("# ").strip()

    sections = re.split(r"\n(?=## )", text)
    chunks = []
    for idx, section in enumerate(sections):
        sec_lines = section.strip().splitlines()
        if not sec_lines:
            continue
        chunks.append({
            "id": f"{policy_code.lower()}-sec-{idx:02d}",
            "policy_code": policy_code,
            "title": title_line,
            "section": sec_lines[0].lstrip("# ").strip(),
            "source_file": file_path.name,
            "content": section.strip(),
        })
    return chunks


def upload_policies_to_blob(credential) -> None:
    account = os.getenv("AZURE_STORAGE_ACCOUNT_NAME", "").strip()
    container = os.getenv("ZAVA_STORAGE_CONTAINER_NAME", "zava-policies").strip()
    if not account:
        print("[Blob] AZURE_STORAGE_ACCOUNT_NAME not set — skipping blob upload.")
        return

    try:
        client = BlobServiceClient(account_url=f"https://{account}.blob.core.windows.net", credential=credential)
        cc = client.get_container_client(container)
        try:
            cc.create_container()
        except Exception:
            pass
        for fp in sorted(POLICY_DIR.glob("*.md")):
            cc.upload_blob(name=fp.name, data=fp.read_bytes(), overwrite=True)
            print(f"[Blob] Uploaded {fp.name} -> {container}")
    except Exception as exc:
        print(f"[Blob] Warning: Blob upload skipped ({type(exc).__name__}: {exc}). Continuing with AI Search indexing...")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--index-name", default=os.getenv("ZAVA_SEARCH_INDEX_NAME", "zava-retail-policies"))
    args = parser.parse_args()

    search_ep = os.environ["AZURE_SEARCH_SERVICE_ENDPOINT"].rstrip("/")
    openai_ep = os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/")
    embed_deploy = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-large")

    cred = get_credential()
    upload_policies_to_blob(cred)

    idx_client = SearchIndexClient(endpoint=search_ep, credential=cred)
    index = SearchIndex(
        name=args.index_name,
        fields=[
            SimpleField(name="id", type=SearchFieldDataType.String, key=True),
            SearchableField(name="policy_code", type=SearchFieldDataType.String, filterable=True),
            SearchableField(name="title", type=SearchFieldDataType.String),
            SearchableField(name="section", type=SearchFieldDataType.String),
            SimpleField(name="source_file", type=SearchFieldDataType.String, filterable=True),
            SearchableField(name="content", type=SearchFieldDataType.String),
            SearchField(
                name="content_vector",
                type=SearchFieldDataType.Collection(SearchFieldDataType.Single),
                searchable=True,
                vector_search_dimensions=3072,
                vector_search_profile_name="zava-hnsw",
            ),
        ],
        vector_search=VectorSearch(
            algorithms=[HnswAlgorithmConfiguration(name="hnsw-algo")],
            profiles=[VectorSearchProfile(name="zava-hnsw", algorithm_configuration_name="hnsw-algo")],
        ),
        semantic_search=SemanticSearch(
            configurations=[
                SemanticConfiguration(
                    name="zava-semantic-config",
                    prioritized_fields=SemanticPrioritizedFields(
                        title_field=SemanticField(field_name="title"),
                        content_fields=[SemanticField(field_name="content")],
                        keywords_fields=[SemanticField(field_name="policy_code"), SemanticField(field_name="section")],
                    ),
                )
            ]
        ),
    )
    idx_client.create_or_update_index(index)
    print(f"[Search] Index '{args.index_name}' ready.")

    aoai = AzureOpenAI(
        azure_endpoint=openai_ep,
        azure_ad_token_provider=get_bearer_token_provider(cred, "https://cognitiveservices.azure.com/.default"),
        api_version="2024-10-21",
    )

    docs = []
    for fp in sorted(POLICY_DIR.glob("*.md")):
        for chunk in chunk_markdown(fp):
            emb = aoai.embeddings.create(model=embed_deploy, input=chunk["content"]).data[0].embedding
            chunk["content_vector"] = emb
            docs.append(chunk)

    sc = SearchClient(endpoint=search_ep, index_name=args.index_name, credential=cred)
    sc.upload_documents(documents=docs)
    print(f"[Search] Indexed {len(docs)} Zava Retail policy chunks into '{args.index_name}'.")


if __name__ == "__main__":
    main()
