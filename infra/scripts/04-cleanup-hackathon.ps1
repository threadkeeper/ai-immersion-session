<#
.SYNOPSIS
    Post-event cleanup script for the Contoso Pharma IT AI Immersion Session.
    Deletes the shared Azure resource group, Fabric workspaces, and optionally the 10 attendee Entra ID accounts.
#>
[CmdletBinding()]
param(
    [string]$ResourceGroup = "rg-pharma-ai-immersion",
    [string]$UserPrefix = "hackuser",
    [switch]$DeleteFabricWorkspaces,
    [switch]$DeleteUsers,
    [switch]$Force
)

$ErrorActionPreference = "Stop"

if (-not $Force) {
    $confirm = Read-Host "Type DELETE to confirm cleanup of RG '$ResourceGroup' (DeleteFabricWorkspaces=$DeleteFabricWorkspaces, DeleteUsers=$DeleteUsers)"
    if ($confirm -ne "DELETE") {
        Write-Host "Cleanup cancelled." -ForegroundColor Yellow
        exit 0
    }
}

if ($DeleteFabricWorkspaces) {
    Write-Host "Deleting Contoso Pharma Fabric workspaces..." -ForegroundColor Yellow
    $token = az account get-access-token --resource "https://api.fabric.microsoft.com" --query accessToken -o tsv
    $headers = @{ Authorization = "Bearer $token" }
    $workspaces = (Invoke-RestMethod -Method GET -Uri "https://api.fabric.microsoft.com/v1/workspaces" -Headers $headers).value
    foreach ($ws in ($workspaces | Where-Object { $_.displayName -like "ws-${UserPrefix}-*" })) {
        Write-Host "  Deleting Fabric workspace: $($ws.displayName) ($($ws.id))"
        Invoke-RestMethod -Method DELETE -Uri "https://api.fabric.microsoft.com/v1/workspaces/$($ws.id)" -Headers $headers | Out-Null
    }
}

Write-Host "Deleting Azure Resource Group '$ResourceGroup' (async)..." -ForegroundColor Yellow
az group delete --name $ResourceGroup --yes --no-wait

if ($DeleteUsers) {
    Write-Host "Deleting attendee Entra ID accounts (${UserPrefix}01..${UserPrefix}10)..." -ForegroundColor Yellow
    $escapedPrefix = [regex]::Escape($UserPrefix)
    $users = (az rest --method get --url "https://graph.microsoft.com/v1.0/users?`$select=id,userPrincipalName&`$top=999" -o json | ConvertFrom-Json).value
    foreach ($u in $users) {
        if ($u.userPrincipalName -match "^${escapedPrefix}(0[1-9]|10)@") {
            Write-Host "  Deleting user: $($u.userPrincipalName)"
            az ad user delete --id $u.id
        }
    }
}

Write-Host "Cleanup initiated successfully!" -ForegroundColor Green
