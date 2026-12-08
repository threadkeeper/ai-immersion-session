<#
.SYNOPSIS
    Provisions Microsoft Fabric workspaces for the Instructor Demo and all 10 attendees,
    assigns them to the target Fabric capacity, grants RBAC, and seeds the Instructor Demo
    workspace with Contoso_Pharma_Lakehouse + all 3 Stream A notebooks.
#>
[CmdletBinding()]
param(
    [string]$CapacityName = "",
    [string]$CapacityId = "",
    [string]$DemoWorkspaceName = "ws-pharma-demo-fabric-iq",
    [string]$CredentialsCsv = (Join-Path (Resolve-Path "$PSScriptRoot\..\..").Path "attendees-credentials.csv")
)

$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path "$PSScriptRoot\..\..").Path

$token = az account get-access-token --resource "https://api.fabric.microsoft.com" --query accessToken -o tsv
$headers = @{
    Authorization  = "Bearer $token"
    "Content-Type" = "application/json"
}

function Invoke-FabricApi {
    param([string]$Method, [string]$Path, [object]$Body = $null)
    $uri = "https://api.fabric.microsoft.com/v1$Path"
    if ($null -ne $Body) {
        $json = $Body | ConvertTo-Json -Depth 20 -Compress
        return Invoke-RestMethod -Method $Method -Uri $uri -Headers $headers -Body $json
    }
    return Invoke-RestMethod -Method $Method -Uri $uri -Headers $headers
}

# Resolve Fabric capacity ID
if ([string]::IsNullOrWhiteSpace($CapacityId)) {
    $caps = (Invoke-FabricApi -Method GET -Path "/capacities").value
    if ([string]::IsNullOrWhiteSpace($CapacityName)) {
        $activeCap = $caps | Where-Object { $_.state -eq "Active" } | Select-Object -First 1
        if (-not $activeCap) { $activeCap = $caps | Select-Object -First 1 }
        if (-not $activeCap) { throw "No Fabric capacities found in this tenant!" }
        $CapacityId = $activeCap.id
        $CapacityName = $activeCap.displayName
    } else {
        $match = $caps | Where-Object { $_.displayName -eq $CapacityName } | Select-Object -First 1
        if (-not $match) { throw "Fabric capacity '$CapacityName' not found. Available: $(($caps.displayName) -join ', ')" }
        $CapacityId = $match.id
    }
}

Write-Host "Using Fabric Capacity: $CapacityName ($CapacityId)" -ForegroundColor Cyan

$existingWorkspaces = (Invoke-FabricApi -Method GET -Path "/workspaces").value

function Ensure-Workspace {
    param([string]$Name, [string]$Description)
    $ws = $existingWorkspaces | Where-Object { $_.displayName -eq $Name } | Select-Object -First 1
    if ($ws) {
        Write-Host "[EXISTS] Workspace '$Name' ($($ws.id))" -ForegroundColor Yellow
        if ($ws.capacityId -ne $CapacityId) {
            Invoke-FabricApi -Method POST -Path "/workspaces/$($ws.id)/assignToCapacity" -Body @{ capacityId = $CapacityId } | Out-Null
            Write-Host "         Assigned to capacity $CapacityName" -ForegroundColor Gray
        }
        return $ws.id
    }
    Write-Host "[CREATE] Workspace '$Name' on capacity $CapacityName..." -ForegroundColor Green
    $created = Invoke-FabricApi -Method POST -Path "/workspaces" -Body @{
        displayName = $Name
        description = $Description
        capacityId  = $CapacityId
    }
    return $created.id
}

function Ensure-RoleAssignment {
    param([string]$WorkspaceId, [string]$ObjectId, [string]$Role)
    try {
        Invoke-FabricApi -Method POST -Path "/workspaces/$WorkspaceId/roleAssignments" -Body @{
            principal = @{ id = $ObjectId; type = "User" }
            role      = $Role
        } | Out-Null
    } catch {
        if ($_.Exception.Message -notmatch "409|AlreadyExists|PrincipalAlreadyExists") {
            Write-Warning "Role assignment ($Role for $ObjectId) warning: $($_.Exception.Message)"
        }
    }
}

# 1. Create Instructor Demo Workspace
$demoWsId = Ensure-Workspace -Name $DemoWorkspaceName -Description "Contoso Pharma IT AI Immersion — Instructor Live Demo Workspace (Fabric IQ)"

# 2. Seed Demo Lakehouse + Eventhouse + 3 Notebooks inside Demo Workspace
$demoItems = (Invoke-FabricApi -Method GET -Path "/workspaces/$demoWsId/items").value
$lh = $demoItems | Where-Object { $_.type -eq "Lakehouse" -and $_.displayName -eq "Contoso_Pharma_Lakehouse" } | Select-Object -First 1
if (-not $lh) {
    Write-Host "[CREATE] Lakehouse 'Contoso_Pharma_Lakehouse' (schema-enabled) in $DemoWorkspaceName..." -ForegroundColor Green
    Invoke-FabricApi -Method POST -Path "/workspaces/$demoWsId/items" -Body @{
        displayName     = "Contoso_Pharma_Lakehouse"
        type            = "Lakehouse"
        creationPayload = @{ enableSchemas = $true }
    } | Out-Null
    Start-Sleep -Seconds 5
    $demoItems = (Invoke-FabricApi -Method GET -Path "/workspaces/$demoWsId/items").value
    $lh = $demoItems | Where-Object { $_.type -eq "Lakehouse" -and $_.displayName -eq "Contoso_Pharma_Lakehouse" } | Select-Object -First 1
}

$eh = $demoItems | Where-Object { $_.type -eq "Eventhouse" -and $_.displayName -eq "ContosoColdChainEH" } | Select-Object -First 1
if (-not $eh) {
    Write-Host "[CREATE] Eventhouse 'ContosoColdChainEH' in $DemoWorkspaceName..." -ForegroundColor Green
    Invoke-FabricApi -Method POST -Path "/workspaces/$demoWsId/eventhouses" -Body @{
        displayName = "ContosoColdChainEH"
        description = "Contoso Pharma Real-Time Cold-Chain IoT Telemetry Eventhouse"
    } | Out-Null
    Start-Sleep -Seconds 8
    $demoItems = (Invoke-FabricApi -Method GET -Path "/workspaces/$demoWsId/items").value
}

$nbFolder = Join-Path $repoRoot "stream-a-fabric-iq\notebooks"
foreach ($nbFile in Get-ChildItem $nbFolder -Filter "*.ipynb" | Sort-Object Name) {
    $nbName = [System.IO.Path]::GetFileNameWithoutExtension($nbFile.Name)
    # Inject default Lakehouse metadata so notebooks run with zero manual attachment
    $nbObj = Get-Content $nbFile.FullName -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($lh) {
        $lhDep = @{
            lakehouse = @{
                default_lakehouse                = $lh.id
                default_lakehouse_name           = $lh.displayName
                default_lakehouse_workspace_id   = $demoWsId
                known_lakehouses                 = @(@{ id = $lh.id })
            }
        }
        $nbObj.metadata | Add-Member -NotePropertyName "dependencies" -NotePropertyValue $lhDep -Force
    }
    $nbBytes = [System.Text.Encoding]::UTF8.GetBytes(($nbObj | ConvertTo-Json -Depth 30))
    $b64 = [Convert]::ToBase64String($nbBytes)
    $defBody = @{
        definition = @{
            format = "ipynb"
            parts  = @(
                @{
                    path        = "artifact.content.ipynb"
                    payload     = $b64
                    payloadType = "InlineBase64"
                }
            )
        }
    }
    $existingNb = $demoItems | Where-Object { $_.type -eq "Notebook" -and $_.displayName -eq $nbName } | Select-Object -First 1
    if ($existingNb) {
        Write-Host "[UPDATE] Notebook '$nbName' in $DemoWorkspaceName..." -ForegroundColor Cyan
        Invoke-FabricApi -Method POST -Path "/workspaces/$demoWsId/items/$($existingNb.id)/updateDefinition" -Body $defBody | Out-Null
    } else {
        Write-Host "[UPLOAD] Notebook '$nbName' into $DemoWorkspaceName..." -ForegroundColor Green
        $defBody["displayName"] = $nbName
        $defBody["type"] = "Notebook"
        Invoke-FabricApi -Method POST -Path "/workspaces/$demoWsId/items" -Body $defBody | Out-Null
    }
    Start-Sleep -Seconds 2
}

# 3. Create 10 Attendee Workspaces & Assign RBAC
if (Test-Path $CredentialsCsv) {
    $attendees = Import-Csv $CredentialsCsv
    foreach ($att in $attendees) {
        if ([string]::IsNullOrWhiteSpace($att.ObjectId)) { continue }
        # Viewer on Instructor Demo workspace
        Ensure-RoleAssignment -WorkspaceId $demoWsId -ObjectId $att.ObjectId -Role "Viewer"

        # Personal sandbox workspace (Admin)
        $wsId = Ensure-Workspace -Name $att.FabricWorkspace -Description "Contoso Pharma AI Immersion personal Fabric IQ workspace for $($att.DisplayName)"
        Ensure-RoleAssignment -WorkspaceId $wsId -ObjectId $att.ObjectId -Role "Admin"
        Start-Sleep -Seconds 1
    }
    Write-Host "`nAll 10 attendee Fabric workspaces provisioned and assigned to capacity '$CapacityName'!" -ForegroundColor Green
} else {
    Write-Warning "Credentials CSV not found at $CredentialsCsv — only Demo workspace was created."
}
