<#
.SYNOPSIS
  Creates Application Insights, connects it to the Foundry project with Entra (project managed identity) auth,
  so Build > Agents > Traces shows server-side traces for the Contoso Pharma agents.

.DESCRIPTION
  Idempotent. Reads AZURE_SUBSCRIPTION_ID, AZURE_RESOURCE_GROUP and MICROSOFT_FOUNDRY_PROJECT_ENDPOINT from the repo-root .env.
  - Log Analytics workspace + workspace-based Application Insights (local/key auth disabled)
  - Monitoring Metrics Publisher for the project managed identity on Application Insights
  - Foundry project connection (category AppInsights, authType ProjectManagedIdentity)

.EXAMPLE
  az login --tenant <tenant>
  .\infra\scripts\05-enable-foundry-tracing.ps1
#>
param(
  [string]$Location = "swedencentral",
  [string]$WorkspaceName = "log-contoso-iq",
  [string]$AppInsightsName = "appi-contoso-iq",
  [string]$ConnectionName = "appinsights-contoso-iq"
)

$ErrorActionPreference = "Stop"
$repoRoot = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$envMap = @{}
Get-Content (Join-Path $repoRoot ".env") | Where-Object { $_ -match '^\s*[A-Za-z0-9_]+=' } | ForEach-Object {
  $k, $v = $_ -split '=', 2; $envMap[$k.Trim()] = $v.Trim().Trim('"')
}
$sub = $envMap["AZURE_SUBSCRIPTION_ID"]
$rg = $envMap["AZURE_RESOURCE_GROUP"]
$endpoint = $envMap["MICROSOFT_FOUNDRY_PROJECT_ENDPOINT"].TrimEnd('/')
$account = ($endpoint -replace '^https://', '').Split('.')[0]
$project = $endpoint.Split('/')[-1]
$projectId = "/subscriptions/$sub/resourceGroups/$rg/providers/Microsoft.CognitiveServices/accounts/$account/projects/$project"

Write-Host "[1/4] Log Analytics workspace $WorkspaceName" -ForegroundColor Green
az monitor log-analytics workspace create -g $rg -n $WorkspaceName -l $Location --subscription $sub -o none
$wsId = az monitor log-analytics workspace show -g $rg -n $WorkspaceName --subscription $sub --query id -o tsv

Write-Host "[2/4] Application Insights $AppInsightsName (Entra-only ingestion)" -ForegroundColor Green
az extension add --name application-insights --only-show-errors 2>$null | Out-Null
az monitor app-insights component create -g $rg -a $AppInsightsName -l $Location --workspace $wsId --kind web --application-type web --subscription $sub -o none
$aiId = az monitor app-insights component show -g $rg -a $AppInsightsName --subscription $sub --query id -o tsv
az resource update --ids $aiId --set properties.DisableLocalAuth=true -o none
$connString = az monitor app-insights component show -g $rg -a $AppInsightsName --subscription $sub --query connectionString -o tsv

Write-Host "[3/4] Monitoring Metrics Publisher -> project managed identity" -ForegroundColor Green
$principal = az rest --method get --url "https://management.azure.com$($projectId)?api-version=2025-10-01-preview" --query identity.principalId -o tsv
$has = az role assignment list --assignee $principal --scope $aiId --query "[?roleDefinitionName=='Monitoring Metrics Publisher'] | length(@)" -o tsv
if ($has -eq "0") {
  az role assignment create --assignee-object-id $principal --assignee-principal-type ServicePrincipal --role "Monitoring Metrics Publisher" --scope $aiId -o none
  Write-Host "  granted to $principal"
} else { Write-Host "  already assigned" }

Write-Host "[4/4] Foundry connection $ConnectionName (ProjectManagedIdentity)" -ForegroundColor Green
$body = @{
  name = $ConnectionName
  type = "Microsoft.MachineLearningServices/workspaces/connections"
  properties = @{
    category = "AppInsights"
    target = $aiId
    authType = "ProjectManagedIdentity"
    isSharedToAll = $true
    metadata = @{ ApiType = "Azure"; ResourceId = $aiId; ApplicationInsightsConnectionString = $connString }
  }
} | ConvertTo-Json -Depth 6 -Compress
$tmp = New-TemporaryFile
Set-Content -Path $tmp -Value $body -Encoding utf8
az rest --method put --url "https://management.azure.com$projectId/connections/$($ConnectionName)?api-version=2025-10-01-preview" --body "@$tmp" --query "{name:name,authType:properties.authType,category:properties.category}" -o json
Remove-Item $tmp -Force

Write-Host "`n[DONE] Traces appear in Foundry under Build > Agents > Traces within a few minutes of running an agent." -ForegroundColor Cyan
