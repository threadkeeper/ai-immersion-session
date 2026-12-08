# Exercise 01: Microsoft Foundry Foundation & Model Deployments

**Estimated Time:** 15 minutes  
**Goal:** Inspect the shared Microsoft Foundry account & project in `rg-pharma-ai-immersion`, verify Entra ID authentication (zero static API keys!), and confirm Python SDK connectivity from VS Code.

---

## Step 1: Explore Microsoft Foundry in the Portal

1. Open [https://ai.azure.com](https://ai.azure.com) in your **InPrivate** browser signed in as `hackuser<NN>@contosopharma.onmicrosoft.com`.
2. Open the shared Foundry Project inside resource group **`rg-pharma-ai-immersion`**.
3. Select **Build → Models** *(classic portal: **Models + endpoints**)* and confirm both deployments are ready:
   - **`gpt-4.1`** (or **`gpt-4o`** / **`gpt-5.4`** — check `.env` `AZURE_OPENAI_CHAT_DEPLOYMENT`) — Reasoning & Agent Orchestration
   - **`text-embedding-3-large`** — Vector embeddings for Foundry IQ semantic retrieval
4. Select **Manage → Project details → Connected resources** *(classic portal: **Management center → Connected resources**)* and verify the connection to the shared **Azure AI Search** service (`disableLocalAuth: true`, Managed Identity authentication).

---

## Step 2: Configure Your Local Python Environment in VS Code

Open a terminal in VS Code inside `ai-immersion-session`:

```powershell
# 1. Authenticate to the hackathon tenant (Entra ID — no API keys!)
az login --tenant contosopharma.onmicrosoft.com

# 2. Copy and populate your .env file (use values from your facilitator)
Copy-Item .env.sample .env

# 3. Create virtual environment & install dependencies
cd stream-b-foundry-iq\src
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

*(Using `uv`? You can simply run `uv venv && .\.venv\Scripts\Activate.ps1 && uv pip install -r requirements.txt`!)*

---

## Step 3: Verify Zero-Key Entra ID Connectivity

Run a quick connectivity check from the terminal (or use GitHub Copilot Chat to inspect `.env` and run it for you):

```powershell
python -c "
import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
load_dotenv('../../.env')
cred = DefaultAzureCredential()
tok = cred.get_token('https://cognitiveservices.azure.com/.default')
print('Entra ID token acquired! Expires:', tok.expires_on)
print('Foundry Endpoint:', os.getenv('AZURE_OPENAI_ENDPOINT'))
print('Search Endpoint:', os.getenv('AZURE_SEARCH_SERVICE_ENDPOINT'))
"
```

---

## ✅ Exercise 01 Checklist
- [ ] Opened the shared Foundry project at `ai.azure.com`
- [ ] Confirmed chat + embedding model deployments are active
- [ ] Verified Entra ID token acquisition via `DefaultAzureCredential` (zero API keys!)

➡️ **Next:** [Exercise 02: Build the Foundry IQ Knowledge Base](./02-foundry-iq-knowledge-base.md)
