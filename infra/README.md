# Hackathon Infrastructure & Provisioning Runbook

This folder contains the Bicep template and PowerShell automation scripts to provision the **Contoso Pharma IT AI Immersion Session** environment on the hackathon tenant (`contosopharma.onmicrosoft.com`) using the **Shared Infra + 10 Attendee Users & Per-User Fabric Workspaces** topology.

---

## What Gets Deployed

| Component | Scope | Details |
|---|---|---|
| **10 Attendee Entra ID Users** | Tenant (`contosopharma.onmicrosoft.com`) | `hackuser01` through `hackuser10` with generated passwords saved locally in gitignored `attendees-credentials.csv` / `.txt` |
| **Shared Resource Group** | `rg-pharma-ai-immersion` | Single governed RG for easy post-event cleanup |
| **Microsoft Foundry Account + Project** | `ai-pharma-...` / `proj-pharma-iq` | Entra ID-only (`disableLocalAuth: true`), `gpt-4.1` + `text-embedding-3-large` deployments |
| **Azure AI Search (Foundry IQ)** | `srch-pharma-...` | Standard SKU, Semantic Search enabled, Entra ID-only, seeded with the 5 Contoso Pharma SOPs + `contoso-pharma-kb` |
| **Azure Storage Account** | `stpharma...` | Blob container `contoso-sops`, Entra ID-only (`allowSharedKeyAccess: false`) |
| **Microsoft Fabric Capacity** | `fabricpharma...` | F8 Fabric capacity (optional if you reuse an existing capacity in the tenant) |
| **11 Fabric Workspaces** | Fabric Portal | `ws-pharma-demo-fabric-iq` (Instructor Demo, pre-seeded with Lakehouse & 3 notebooks, attendees = Viewer) + `ws-pharma-01-fabric-iq`..`ws-pharma-10-fabric-iq` (attendees = Admin) |

---

## Execution Order

```powershell
# 0. Sign in to the hackathon tenant as Global Admin / Subscription Owner
az login --tenant contosopharma.onmicrosoft.com

# 1. Create 10 attendee Entra ID accounts (writes gitignored attendees-credentials.csv)
.\infra\scripts\01-create-attendee-users.ps1 -UserPrefix hackuser -Count 10

# 2. Deploy shared Azure Foundry IQ + AI Search + Storage + Fabric Capacity, grant RBAC, and seed SOP index
.\infra\scripts\02-deploy-hackathon-infra.ps1 -ResourceGroup rg-pharma-ai-immersion -Location swedencentral

# 3. Create 1 Instructor Demo workspace + 10 Attendee Fabric workspaces and seed Demo notebooks
.\infra\scripts\03-provision-fabric-workspaces.ps1 -CapacityName <fabric-capacity-name>

# 4. After the session: Clean up everything to stop spend!
.\infra\scripts\04-cleanup-hackathon.ps1 -ResourceGroup rg-pharma-ai-immersion -DeleteFabricWorkspaces -DeleteUsers
```

> **Security Note:** Never commit `attendees-credentials.csv`, `attendees-credentials.txt`, or `.env` to Git. All three patterns are blocked in `.gitignore`.
