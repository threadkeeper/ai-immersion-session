"""
03 — Zava Retail L300 Multi-Agent Orchestration Demo (Supervisor + 3 Specialists)

Executes the exact official Microsoft L300 Foundry IQ TechLab routing architecture:
  Supervisor-Agent -> Sales-Associate-Agent | Rewards-Campaign-Agent | Inventory-Agent
grounded in Zava Retail policies (Azure AI Search / Foundry IQ) and Zava operational
context (Fabric IQ), using zero-key Microsoft Entra ID auth.

Usage:
    python standard-l300-zava-retail/foundry-iq/src/03_run_zava_multi_agent_demo.py
    python standard-l300-zava-retail/foundry-iq/src/03_run_zava_multi_agent_demo.py --prompt "Can you tell me Joe's customer loyalty tier and discount?"
"""

import argparse
import json
import os
from pathlib import Path
from dotenv import load_dotenv
from azure.identity import AzureCliCredential, DefaultAzureCredential, get_bearer_token_provider
from azure.search.documents import SearchClient
from openai import AzureOpenAI

REPO_ROOT = Path(__file__).resolve().parents[3]
load_dotenv(REPO_ROOT / ".env", override=True)

OFFICIAL_PROMPTS = [
    "Hey! I'm planning to paint my living room but I'm not sure which color would look best. Can you recommend some paint shades?",
    "Can you tell me Joe's customer loyalty tier and discount?",
    "Which products are at risk of stockout, and how can we optimize inventory to avoid shortages?",
    "Which products are driving high return volumes that are impacting available inventory levels, and how should inventory planning be adjusted?",
]

FABRIC_SNAPSHOT = {
    "paintProducts": [
        {"sku": "PRD-PNT-01", "name": "Zava Matte Sage Whisper Paint 1Gal", "priceUSD": 44.99, "stock": 210, "promo": "Holiday Room Refresh 15% Off"},
        {"sku": "PRD-PNT-02", "name": "Zava Warm Alabaster Eggshell 1Gal", "priceUSD": 42.99, "stock": 175, "promo": "Holiday Room Refresh 15% Off"},
        {"sku": "PRD-PNT-03", "name": "Zava Nordic Slate Accent Paint 1Gal", "priceUSD": 46.99, "stock": 130, "promo": "Holiday Room Refresh 15% Off"},
    ],
    "customers": {
        "Joe": {"customerId": "CUST-10021", "loyaltyTier": "Platinum", "rewardPoints": 18450, "blackFridayDiscountPct": 32.40}
    },
    "stockoutRisks": [
        {"sku": "PRD-TLS-04", "name": "Zava ProDrill 20V Brushless Kit", "store": "STR-401 Boston Harbor", "availableStock": 11, "reorderPoint": 80, "forecastUnits": 260, "confidence": 0.54},
        {"sku": "PRD-TLS-04", "name": "Zava ProDrill 20V Brushless Kit", "store": "STR-101 Seattle Flagship", "availableStock": 14, "reorderPoint": 80, "forecastUnits": 185, "confidence": 0.59},
        {"sku": "PRD-LGT-06", "name": "Zava SmartGlow Wi-Fi Dimmer 4-Pack", "store": "STR-401 Boston Harbor", "availableStock": 18, "reorderPoint": 90, "forecastUnits": 210, "confidence": 0.71},
    ],
    "highReturns": [
        {"sku": "PRD-LGT-06", "name": "Zava SmartGlow Wi-Fi Dimmer 4-Pack", "unitsReturned": 23, "unitsSold": 60, "returnRatePct": 38.3, "reason": "Wi-Fi pairing firmware defect & legacy dimmer compatibility"},
        {"sku": "PRD-TLS-04", "name": "Zava ProDrill 20V Brushless Kit", "unitsReturned": 4, "unitsSold": 40, "returnRatePct": 10.0, "reason": "Battery charger pack missing"},
    ],
}

SUPERVISOR_INSTRUCTIONS = """You are the Supervisor Agent responsible for routing user queries to the appropriate specialized agent.
Agent Routing Rules:
1. Sales-Associate-Agent: Product recommendations, DIY project guidance, paint/interior design suggestions, product comparisons.
2. Rewards-Campaign-Agent: Loyalty programs, reward points, promotional campaigns, Black Friday discounts, customer-specific loyalty tiers.
3. Inventory-Agent: Product availability, inventory levels, stockout risks, return volume impact on inventory, warehouse/store replenishment.

Return ONLY the exact agent name with no extra text:
Sales-Associate-Agent OR Rewards-Campaign-Agent OR Inventory-Agent"""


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


def retrieve_policies(search_client: SearchClient, query: str, top: int = 3) -> str:
    results = search_client.search(search_text=query, top=top)
    excerpts = []
    for r in results:
        excerpts.append(f"[{r.get('policy_code', 'POLICY')} | {r.get('section', '')}]\n{r.get('content', '')}")
    return "\n\n---\n\n".join(excerpts)


def run_prompt(aoai: AzureOpenAI, deploy: str, search_client: SearchClient, user_prompt: str) -> None:
    print("=" * 80)
    print(f"USER PROMPT: {user_prompt}")

    route = aoai.chat.completions.create(
        model=deploy,
        temperature=0,
        messages=[
            {"role": "system", "content": SUPERVISOR_INSTRUCTIONS},
            {"role": "user", "content": user_prompt},
        ],
    ).choices[0].message.content.strip()
    print(f"[TRACE] Supervisor-Agent routed -> {route}")

    policy_ctx = retrieve_policies(search_client, user_prompt)
    specialist_sys = (
        f"You are Zava Retail's {route}. Answer concisely in bullet points using ONLY the provided "
        f"Fabric IQ operational data and Foundry IQ policy excerpts. Always cite Policy IDs (e.g. ZAVA-RET-001, ZAVA-LOY-002, ZAVA-INV-003)."
    )
    answer = aoai.chat.completions.create(
        model=deploy,
        temperature=0.1,
        messages=[
            {"role": "system", "content": specialist_sys},
            {
                "role": "user",
                "content": (
                    f"Question: {user_prompt}\n\n"
                    f"Fabric IQ Operational Snapshot:\n{json.dumps(FABRIC_SNAPSHOT, indent=2)}\n\n"
                    f"Foundry IQ Policy Excerpts:\n{policy_ctx}"
                ),
            },
        ],
    ).choices[0].message.content.strip()
    print(f"\n[{route} RESPONSE]\n{answer}\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", default="", help="Run a single custom prompt instead of all 4 official L300 prompts")
    args = parser.parse_args()

    cred = get_credential()
    aoai = AzureOpenAI(
        azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"].rstrip("/"),
        azure_ad_token_provider=get_bearer_token_provider(cred, "https://cognitiveservices.azure.com/.default"),
        api_version="2024-10-21",
    )
    sc = SearchClient(
        endpoint=os.environ["AZURE_SEARCH_SERVICE_ENDPOINT"].rstrip("/"),
        index_name=os.getenv("ZAVA_SEARCH_INDEX_NAME", "zava-retail-policies"),
        credential=cred,
    )
    deploy = os.getenv("AZURE_OPENAI_CHAT_DEPLOYMENT", "gpt-4.1")

    prompts = [args.prompt] if args.prompt else OFFICIAL_PROMPTS
    for p in prompts:
        run_prompt(aoai, deploy, sc, p)


if __name__ == "__main__":
    main()
