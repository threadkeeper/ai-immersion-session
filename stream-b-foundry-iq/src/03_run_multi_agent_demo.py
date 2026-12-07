"""
03 — Contoso Pharma Multi-Agent Orchestration Grounded on Foundry IQ + Fabric IQ.

Demonstrates a Supervisor Agent coordinating 3 specialized agents:
  1. Cold-Chain & Logistics Agent
  2. GMP Quality & Regulatory Agent
  3. Supply Allocation Agent

All policy grounding is retrieved live from Azure AI Search (Foundry IQ Knowledge Base /
Hybrid Semantic Search) using Entra ID authentication (zero static API keys!), combined
with structured operational context matching Stream A's Fabric IQ Ontology.

Usage:
    python 03_run_multi_agent_demo.py
    python 03_run_multi_agent_demo.py --shipment SHP-9009
"""

import argparse
import json
import os
import sys
from pathlib import Path
from dotenv import load_dotenv
from azure.identity import AzureCliCredential, DefaultAzureCredential, get_bearer_token_provider
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery
from openai import AzureOpenAI
from rich.console import Console
from rich.panel import Panel

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

REPO_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(REPO_ROOT / ".env", override=True)
console = Console(force_terminal=False)

# Operational snapshots matching Stream A (ContosoPharmaSupplyChainOntology)
# When Fabric Data Agent federation is enabled in Foundry Portal, these facts are queried live from OneLake/Ontology.
FABRIC_IQ_OPERATIONAL_CONTEXT = {
    "SHP-9002": {
        "shipmentId": "SHP-9002",
        "batchId": "BATCH-26-102",
        "product": "ContosoVax-A Cold-Chain Vial (PROD-VAC-01, allowed 2.0C-8.0C)",
        "manufacturingSite": "Harbor City Sterile Manufacturing Hub (SITE-HBC-01, North Region)",
        "batchQAStatus": "Quarantined",
        "batchYieldPercent": 91.2,
        "peakRecordedTempC": 11.4,
        "latestTelemetryConfidenceScore": 0.42,
        "carrier": "CryoFreight Logistics (3 cold-chain excursions in past 30 days: SHP-9002, SHP-9005, SHP-9009)",
        "distributionHub": "Harbor City Logistics Hub (HUB-HBC-01, current cold-storage utilization 86.5%)",
        "affectedOrders": [
            {"orderId": "ORD-5002", "hospital": "Northstar General Hospital", "tier": "Tier-1", "slaHours": 12, "priority": "Critical", "units": 4000},
            {"orderId": "ORD-5003", "hospital": "Harbor Central Medical Center", "tier": "Tier-1", "slaHours": 12, "priority": "Critical", "units": 3500},
        ],
        "alternateReleasedStock": "BATCH-26-101 (ContosoVax-A, Released, 45,000 units at Harbor City Sterile Hub) & qualified carrier Fabrikam Cold Express (0 excursions); Southern Coast Cold Hub at 64.0% utilization.",
    },
    "SHP-9009": {
        "shipmentId": "SHP-9009",
        "batchId": "BATCH-26-109",
        "product": "ContosoBioPen Cold-Chain (PROD-BIO-04, allowed 2.0C-8.0C)",
        "manufacturingSite": "Oakridge Sterile & Specialty (SITE-OAK-05, East Region, AuditScheduled)",
        "batchQAStatus": "Quarantined",
        "batchYieldPercent": 90.8,
        "peakRecordedTempC": 10.2,
        "latestTelemetryConfidenceScore": 0.84,
        "carrier": "CryoFreight Logistics (3 cold-chain excursions in past 30 days)",
        "distributionHub": "WestPort Cold Gateway (HUB-WPT-05, current utilization 89.2%)",
        "affectedOrders": [
            {"orderId": "ORD-5010", "hospital": "EastCentral University Hospital", "tier": "Tier-1", "slaHours": 24, "priority": "Critical", "units": 4200},
        ],
        "alternateReleasedStock": "Qualified EU carrier Northwind BioLogistics (0 excursions).",
    },
}


class FoundryIQClient:
    def __init__(self) -> None:
        tenant_id = os.getenv("AZURE_TENANT_ID", "").strip() or None
        try:
            self.credential = AzureCliCredential(tenant_id=tenant_id)
            self.credential.get_token("https://management.azure.com/.default")
        except Exception:
            self.credential = DefaultAzureCredential(
                exclude_visual_studio_code_credential=True,
                exclude_shared_token_cache_credential=True,
            )
        self.search_endpoint = os.environ["AZURE_SEARCH_SERVICE_ENDPOINT"]
        self.index_name = os.getenv("AZURE_SEARCH_INDEX_NAME", "contoso-pharma-sops")
        self.openai_endpoint = os.environ["AZURE_OPENAI_ENDPOINT"]
        self.chat_deployment = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4.1")
        self.embedding_deployment = os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT", "text-embedding-3-large")

        token_provider = get_bearer_token_provider(
            self.credential, "https://cognitiveservices.azure.com/.default"
        )
        self.aoai = AzureOpenAI(
            azure_endpoint=self.openai_endpoint,
            azure_ad_token_provider=token_provider,
            api_version="2024-10-21",
        )
        self.search = SearchClient(
            endpoint=self.search_endpoint,
            index_name=self.index_name,
            credential=self.credential,
        )

    def retrieve_sops(self, query: str, top_k: int = 4) -> str:
        """Hybrid vector + semantic retrieval from Foundry IQ Azure AI Search index."""
        emb = self.aoai.embeddings.create(model=self.embedding_deployment, input=query).data[0].embedding
        results = self.search.search(
            search_text=query,
            vector_queries=[VectorizedQuery(vector=emb, k_nearest_neighbors=top_k, fields="content_vector")],
            query_type="semantic",
            semantic_configuration_name="pharma-semantic-config",
            top=top_k,
        )
        passages = []
        for r in results:
            passages.append(f"[{r['sop_code']} — {r['section']}]\n{r['content']}")
        return "\n\n---\n\n".join(passages)

    def run_agent(self, role_name: str, system_prompt: str, user_prompt: str) -> str:
        resp = self.aoai.chat.completions.create(
            model=self.chat_deployment,
            temperature=0.1,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return resp.choices[0].message.content or ""


def run_multi_agent_workflow(shipment_id: str) -> str:
    client = FoundryIQClient()
    ops_context = FABRIC_IQ_OPERATIONAL_CONTEXT[shipment_id]
    ops_json = json.dumps(ops_context, indent=2)

    console.print(Panel.fit(
        f"[bold cyan]Contoso Pharma Multi-Agent Foundry IQ + Fabric IQ Orchestration[/bold cyan]\n"
        f"Scenario: [yellow]{shipment_id}[/yellow] · Batch: [yellow]{ops_context['batchId']}[/yellow] · Product: {ops_context['product']}",
        border_style="cyan",
    ))

    # Specialist 1: Cold-Chain & Logistics
    sop_cc = client.retrieve_sops(f"cold chain temperature excursion quarantine carrier probation {ops_context['product']}")
    cc_out = client.run_agent(
        "Cold-Chain & Logistics Specialist",
        "You are Contoso Pharma's Cold-Chain & Logistics Specialist. Classify excursion severity, sensor confidence impact, and carrier probation strictly using the provided SOP excerpts. Cite SOP IDs explicitly. Never invent rules.",
        f"OPERATIONAL CONTEXT (Fabric IQ):\n{ops_json}\n\nFOUNDATIONAL SOPs (Foundry IQ):\n{sop_cc}",
    )
    console.print(Panel(cc_out, title="Specialist 1 · Cold-Chain & Logistics Agent", border_style="blue"))

    # Specialist 2: GMP Quality & Regulatory
    sop_qa = client.retrieve_sops(f"sterile batch quarantine CAPA yield NRA ERA deviation reporting {ops_context['manufacturingSite']}")
    qa_out = client.run_agent(
        "GMP Quality & Regulatory Specialist",
        "You are Contoso Pharma's GMP Quality & Regulatory Affairs Specialist. Evaluate batch QA status, yield CAPA triggers, Qualified Person release gates, and exact NRA/ERA regulatory notification deadlines strictly using the provided SOP excerpts. Cite SOP IDs.",
        f"OPERATIONAL CONTEXT (Fabric IQ):\n{ops_json}\n\nFOUNDATIONAL SOPs (Foundry IQ):\n{sop_qa}",
    )
    console.print(Panel(qa_out, title="Specialist 2 · GMP Quality & Regulatory Agent", border_style="magenta"))

    # Specialist 3: Supply Allocation & Hospital SLA
    sop_sc = client.retrieve_sops("Tier-1 hospital SLA emergency reallocation hub capacity overflow 85 percent")
    sc_out = client.run_agent(
        "Supply Allocation Specialist",
        "You are Contoso Pharma's Supply Chain Allocation Specialist. Build an emergency Tier-1 hospital replenishment plan, alternate carrier selection, and distribution hub overflow mitigation strictly following the SOP excerpts. Cite SOP IDs.",
        f"OPERATIONAL CONTEXT (Fabric IQ):\n{ops_json}\n\nFOUNDATIONAL SOPs (Foundry IQ):\n{sop_sc}",
    )
    console.print(Panel(sc_out, title="Specialist 3 · Supply Allocation Agent", border_style="green"))

    # Supervisor Agent Synthesis
    sop_it = client.retrieve_sops("AI agent governance human in the loop Qualified Person sign off Entra Agent ID")
    supervisor_out = client.run_agent(
        "Supervisor Agent",
        (
            "You are the Contoso Pharma Operations Supervisor Agent. Synthesize the three specialist assessments into a "
            "crisp, board-ready Executive Incident Action Plan with:\n"
            "1. Immediate Patient-Safety & Quarantine Actions (0-4 hours)\n"
            "2. Regulatory & CAPA Deadlines\n"
            "3. Tier-1 Hospital SLA Replenishment & Carrier/Hub Mitigation\n"
            "4. Explicit Human-in-the-Loop Approval Gates per SOP-IT-031\n"
            "Every single rule must cite its SOP code (SOP-CC-001, SOP-QA-014, SOP-SC-022, SOP-REG-009, SOP-IT-031)."
        ),
        (
            f"OPERATIONAL CONTEXT:\n{ops_json}\n\n"
            f"COLD-CHAIN SPECIALIST:\n{cc_out}\n\n"
            f"GMP & REGULATORY SPECIALIST:\n{qa_out}\n\n"
            f"SUPPLY ALLOCATION SPECIALIST:\n{sc_out}\n\n"
            f"AI GOVERNANCE POLICY (SOP-IT-031):\n{sop_it}"
        ),
    )
    console.print(Panel(supervisor_out, title="Supervisor Agent · Unified Executive Action Brief", border_style="bold yellow"))
    return supervisor_out


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Contoso Pharma Foundry IQ Multi-Agent Demo")
    parser.add_argument("--shipment", choices=list(FABRIC_IQ_OPERATIONAL_CONTEXT.keys()), default="SHP-9002")
    args = parser.parse_args()
    run_multi_agent_workflow(args.shipment)


if __name__ == "__main__":
    main()
