"""
Stream C Use Case 2 — Vibe-Codable Microsoft Fabric Excel-to-App Web Server (FastAPI).

Features:
  - Real Microsoft Entra ID authentication right from the browser (Device Code flow OR active Azure CLI session)
    so attendees authenticate with their hackathon tenant user without needing custom Entra App Registrations!
  - Loads contoso_fleet_depot_operations.xlsx (or any user-uploaded .xlsx workbook)
  - Browser data-capture form stamping verified Entra UPN & UTC timestamp
  - Real-time transformation engine (Budget Variance, Cost/Unit, Compliance Score, Risk Tier)
  - Direct OneLake DFS REST API sync to the attendee's Microsoft Fabric Lakehouse using their live Entra ID token
  - Live interactive KPI & chart reporting API

Run:
    cd stream-c-copilot-vs-claude/use-case-2-fabric-excel-app/app
    uv run --with-requirements requirements.txt uvicorn server:app --reload --port 8080
"""

from __future__ import annotations

import base64
import io
import json
import os
import subprocess
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import msal
import pandas as pd
import requests
from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from transform import build_summary, load_excel_workbook, transform_records

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR.parent / "data"
REPO_ROOT = APP_DIR.parents[2]
load_dotenv(REPO_ROOT / ".env", override=False)

DEFAULT_EXCEL = DATA_DIR / "contoso_fleet_depot_operations.xlsx"
AZURE_CLI_PUBLIC_CLIENT_ID = "04b07795-8ddb-461a-bbee-02f9e1bf7b46"

app = FastAPI(title="Contoso Pharma — Fabric Excel-to-App Studio")
app.mount("/static", StaticFiles(directory=str(APP_DIR / "static")), name="static")

# In-memory workshop session state (easily swappable for Fabric SQL DB / Lakehouse)
STATE: dict[str, Any] = {
    "raw_records": [],
    "targets": {},
    "source_filename": DEFAULT_EXCEL.name,
    "auth": {
        "authenticated": False,
        "upn": None,
        "display_name": None,
        "tenant_id": os.getenv("AZURE_TENANT_ID", ""),
        "onelake_token": None,
        "auth_mode": None,
    },
    "device_flow": {
        "status": "idle",
        "message": "",
        "user_code": "",
        "verification_uri": "",
        "error": "",
    },
    "last_fabric_sync": None,
}


def _init_data() -> None:
    if DEFAULT_EXCEL.exists():
        recs, targets = load_excel_workbook(DEFAULT_EXCEL)
        STATE["raw_records"] = recs
        STATE["targets"] = targets


_init_data()


def _decode_jwt_claims(token: str) -> dict[str, Any]:
    try:
        payload = token.split(".")[1]
        payload += "=" * ((4 - len(payload) % 4) % 4)
        return json.loads(base64.urlsafe_b64decode(payload).decode("utf-8"))
    except Exception:
        return {}


class CapturePayload(BaseModel):
    CaptureDate: str = Field(default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%d"))
    Branch: str
    Region: str = ""
    AssetUnitId: str
    Category: str = "Cold-Chain Fleet"
    UnitsHandled: int = Field(gt=0)
    PlannedBudgetUSD: float = Field(ge=0)
    ActualSpendUSD: float = Field(ge=0)
    OnTimeDeliveryPct: float = Field(ge=0, le=100)
    IncidentCount: int = Field(ge=0, default=0)
    Notes: str = ""


class DeviceCodeRequest(BaseModel):
    tenant: str = ""


class FabricSyncRequest(BaseModel):
    workspace_name: str
    lakehouse_name: str = "Contoso_Pharma_Lakehouse"
    target_path: str = "Files/captured_operations/transformed_operations.csv"


@app.get("/")
def serve_home() -> FileResponse:
    return FileResponse(str(APP_DIR / "static" / "index.html"))


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "source_file": STATE["source_filename"],
        "record_count": len(STATE["raw_records"]),
        "authenticated": STATE["auth"]["authenticated"],
    }


@app.get("/api/auth/status")
def auth_status() -> dict[str, Any]:
    a = STATE["auth"]
    return {
        "authenticated": a["authenticated"],
        "upn": a["upn"],
        "display_name": a["display_name"],
        "tenant_id": a["tenant_id"],
        "auth_mode": a["auth_mode"],
        "has_onelake_token": bool(a["onelake_token"]),
        "default_workspace": os.getenv("FABRIC_WORKSPACE_NAME", "ws-pharma-01-fabric-iq"),
        "default_lakehouse": os.getenv("FABRIC_LAKEHOUSE_NAME", "Contoso_Pharma_Lakehouse"),
    }


@app.post("/api/auth/cli")
def auth_via_azure_cli() -> dict[str, Any]:
    """Authenticate using the attendee's active `az login` hackathon tenant session."""
    try:
        tok_out = subprocess.check_output(
            ["az", "account", "get-access-token", "--resource", "https://storage.azure.com", "--query", "accessToken", "-o", "tsv"],
            text=True,
            stderr=subprocess.STDOUT,
            timeout=20,
        ).strip()
        if not tok_out or "." not in tok_out:
            raise RuntimeError("Could not acquire Entra ID OneLake token from Azure CLI.")
        claims = _decode_jwt_claims(tok_out)
        upn = claims.get("upn") or claims.get("preferred_username") or claims.get("unique_name") or "cli-user"
        name = claims.get("name") or upn.split("@")[0]
        tid = claims.get("tid") or os.getenv("AZURE_TENANT_ID", "")
        STATE["auth"] = {
            "authenticated": True,
            "upn": upn,
            "display_name": name,
            "tenant_id": tid,
            "onelake_token": tok_out,
            "auth_mode": "Azure CLI (Entra ID)",
        }
        return auth_status()
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Azure CLI sign-in failed. Run 'az login --tenant <your-tenant>' first. ({exc})")


@app.post("/api/auth/device-code/start")
def start_device_code(req: DeviceCodeRequest) -> dict[str, Any]:
    """Start Microsoft Entra ID Device Code Flow right from the browser (no App Registration required)."""
    tenant = req.tenant.strip() or os.getenv("AZURE_TENANT_ID", "").strip() or "organizations"
    authority = f"https://login.microsoftonline.com/{tenant}"
    pca = msal.PublicClientApplication(client_id=AZURE_CLI_PUBLIC_CLIENT_ID, authority=authority)
    flow = pca.initiate_device_flow(scopes=["https://storage.azure.com/user_impersonation"])
    if "user_code" not in flow:
        raise HTTPException(status_code=500, detail=f"Failed to start Entra device code flow: {flow}")

    STATE["device_flow"] = {
        "status": "pending",
        "message": flow.get("message", ""),
        "user_code": flow["user_code"],
        "verification_uri": flow.get("verification_uri", "https://microsoft.com/devicelogin"),
        "error": "",
    }

    def _complete_flow() -> None:
        result = pca.acquire_token_by_device_flow(flow)
        if "access_token" in result:
            tok = result["access_token"]
            claims = _decode_jwt_claims(tok)
            upn = claims.get("upn") or claims.get("preferred_username") or "entra-user"
            name = claims.get("name") or upn.split("@")[0]
            STATE["auth"] = {
                "authenticated": True,
                "upn": upn,
                "display_name": name,
                "tenant_id": claims.get("tid", tenant),
                "onelake_token": tok,
                "auth_mode": "Entra ID Device Code (Browser)",
            }
            STATE["device_flow"]["status"] = "completed"
        else:
            STATE["device_flow"]["status"] = "error"
            STATE["device_flow"]["error"] = result.get("error_description") or str(result)

    threading.Thread(target=_complete_flow, daemon=True).start()
    return STATE["device_flow"]


@app.get("/api/auth/device-code/status")
def device_code_status() -> dict[str, Any]:
    return {
        "flow": STATE["device_flow"],
        "auth": auth_status(),
    }


@app.post("/api/auth/logout")
def logout() -> dict[str, Any]:
    STATE["auth"] = {
        "authenticated": False,
        "upn": None,
        "display_name": None,
        "tenant_id": os.getenv("AZURE_TENANT_ID", ""),
        "onelake_token": None,
        "auth_mode": None,
    }
    return auth_status()


@app.get("/api/data")
def get_data(branch: str = "", risk: str = "") -> dict[str, Any]:
    transformed = transform_records(STATE["raw_records"], STATE["targets"])
    filtered = transformed
    if branch:
        filtered = [r for r in filtered if r["Branch"] == branch]
    if risk:
        filtered = [r for r in filtered if r["RiskTier"] == risk.upper()]
    return {
        "source_file": STATE["source_filename"],
        "branches": sorted(STATE["targets"].keys()),
        "summary": build_summary(filtered),
        "records": list(reversed(filtered)),
        "last_fabric_sync": STATE["last_fabric_sync"],
    }


@app.post("/api/captures")
def add_capture(payload: CapturePayload) -> dict[str, Any]:
    next_num = 1001 + len(STATE["raw_records"])
    captured_by = STATE["auth"]["upn"] or "guest-local-preview@contosopharma.onmicrosoft.com"
    region = payload.Region or STATE["targets"].get(payload.Branch, {}).get("Region", "General")

    new_row = {
        "CaptureId": f"CAP-{next_num}",
        "CaptureDate": payload.CaptureDate,
        "Branch": payload.Branch,
        "Region": region,
        "AssetUnitId": payload.AssetUnitId,
        "Category": payload.Category,
        "UnitsHandled": payload.UnitsHandled,
        "PlannedBudgetUSD": payload.PlannedBudgetUSD,
        "ActualSpendUSD": payload.ActualSpendUSD,
        "OnTimeDeliveryPct": payload.OnTimeDeliveryPct,
        "IncidentCount": payload.IncidentCount,
        "Notes": payload.Notes,
        "CapturedBy": captured_by,
    }
    STATE["raw_records"].append(new_row)
    transformed_row = transform_records([new_row], STATE["targets"])[0]
    return {"created": transformed_row, "total_records": len(STATE["raw_records"])}


@app.post("/api/upload-excel")
async def upload_excel(file: UploadFile = File(...)) -> dict[str, Any]:
    if not file.filename or not file.filename.lower().endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="Please upload an .xlsx Excel file.")
    content = await file.read()
    tmp_path = DATA_DIR / f"_uploaded_{file.filename}"
    tmp_path.write_bytes(content)
    try:
        recs, targets = load_excel_workbook(tmp_path)
        STATE["raw_records"] = recs
        STATE["targets"] = targets
        STATE["source_filename"] = file.filename
        return {"loaded_records": len(recs), "source_file": file.filename}
    finally:
        tmp_path.unlink(missing_ok=True)


@app.get("/api/export/csv")
def export_csv() -> StreamingResponse:
    transformed = transform_records(STATE["raw_records"], STATE["targets"])
    csv_text = pd.DataFrame(transformed).to_csv(index=False)
    return StreamingResponse(
        io.BytesIO(csv_text.encode("utf-8")),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=transformed_operations.csv"},
    )


@app.post("/api/fabric/sync")
def sync_to_fabric_onelake(req: FabricSyncRequest) -> dict[str, Any]:
    """Push transformed CSV directly into the user's Microsoft Fabric Lakehouse via OneLake DFS REST API."""
    token = STATE["auth"].get("onelake_token")
    if not token:
        raise HTTPException(
            status_code=401,
            detail="Please sign in with your Hackathon Tenant (Entra ID) first so the app can authenticate to OneLake.",
        )

    transformed = transform_records(STATE["raw_records"], STATE["targets"])
    csv_bytes = pd.DataFrame(transformed).to_csv(index=False).encode("utf-8")

    ws = req.workspace_name.strip()
    lh = req.lakehouse_name.strip()
    if not lh.endswith(".Lakehouse"):
        lh = f"{lh}.Lakehouse"
    rel_path = req.target_path.lstrip("/")
    base_url = f"https://onelake.dfs.fabric.microsoft.com/{ws}/{lh}/{rel_path}"
    headers = {"Authorization": f"Bearer {token}", "x-ms-version": "2023-11-03"}

    # 0. Ensure parent directory exists in OneLake DFS
    if "/" in rel_path:
        parent_dir = rel_path.rsplit("/", 1)[0]
        dir_url = f"https://onelake.dfs.fabric.microsoft.com/{ws}/{lh}/{parent_dir}"
        r0 = requests.put(f"{dir_url}?resource=directory", headers=headers, timeout=30)
        if r0.status_code not in (200, 201, 409):
            raise HTTPException(status_code=r0.status_code, detail=f"OneLake directory create failed ({r0.status_code}): {r0.text[:300]}")

    # 1. Create file in OneLake DFS
    r1 = requests.put(f"{base_url}?resource=file", headers=headers, timeout=30)
    if r1.status_code not in (200, 201):
        raise HTTPException(status_code=r1.status_code, detail=f"OneLake create failed ({r1.status_code}): {r1.text[:300]}")

    # 2. Append CSV bytes
    r2 = requests.patch(
        f"{base_url}?action=append&position=0",
        headers={**headers, "Content-Type": "text/csv"},
        data=csv_bytes,
        timeout=30,
    )
    if r2.status_code not in (200, 202):
        raise HTTPException(status_code=r2.status_code, detail=f"OneLake append failed ({r2.status_code}): {r2.text[:300]}")

    # 3. Flush file
    r3 = requests.patch(
        f"{base_url}?action=flush&position={len(csv_bytes)}",
        headers=headers,
        timeout=30,
    )
    if r3.status_code not in (200, 201):
        raise HTTPException(status_code=r3.status_code, detail=f"OneLake flush failed ({r3.status_code}): {r3.text[:300]}")

    sync_info = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "onelake_path": f"{ws}/{lh}/{rel_path}",
        "rows_synced": len(transformed),
        "bytes_written": len(csv_bytes),
        "synced_by": STATE["auth"]["upn"],
    }
    STATE["last_fabric_sync"] = sync_info
    return sync_info
