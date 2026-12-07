"""
Automated Transformation Engine for Stream C Use Case 2.

Reads raw operational captures + branch targets from Excel (or newly submitted web rows),
joins target thresholds, and computes business KPIs:
  - BudgetVarianceUSD / BudgetVariancePct
  - CostPerUnitUSD
  - ComplianceScore (0-100)
  - RiskTier (GREEN / AMBER / RED)
"""

from __future__ import annotations
from pathlib import Path
from typing import Any
import pandas as pd


DEFAULT_TARGETS = {
    "Harbor City Depot": {"Region": "Coastal Region", "MonthlyBudgetCapUSD": 160000, "MinOnTimePct": 96.0, "MaxIncidentThreshold": 1},
    "Metro Central Hub": {"Region": "Central Region", "MonthlyBudgetCapUSD": 230000, "MinOnTimePct": 96.5, "MaxIncidentThreshold": 1},
    "Bayview Sterile Depot": {"Region": "Southern Region", "MonthlyBudgetCapUSD": 110000, "MinOnTimePct": 96.0, "MaxIncidentThreshold": 1},
    "Southern Coast Hub": {"Region": "Southern Region", "MonthlyBudgetCapUSD": 145000, "MinOnTimePct": 96.5, "MaxIncidentThreshold": 1},
    "WestPort Gateway": {"Region": "West Region", "MonthlyBudgetCapUSD": 220000, "MinOnTimePct": 97.0, "MaxIncidentThreshold": 1},
}


def load_excel_workbook(xlsx_path: Path) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    """Load Monthly_Captures and Branch_Targets from an Excel workbook."""
    xl = pd.ExcelFile(xlsx_path)
    sheet_captures = "Monthly_Captures" if "Monthly_Captures" in xl.sheet_names else xl.sheet_names[0]
    df_cap = xl.parse(sheet_captures).fillna("")
    records = df_cap.to_dict(orient="records")

    targets = dict(DEFAULT_TARGETS)
    if "Branch_Targets" in xl.sheet_names:
        df_t = xl.parse("Branch_Targets").fillna("")
        for row in df_t.to_dict(orient="records"):
            branch = str(row.get("Branch", "")).strip()
            if branch:
                targets[branch] = {
                    "Region": str(row.get("Region", "General")),
                    "MonthlyBudgetCapUSD": float(row.get("MonthlyBudgetCapUSD", 150000) or 150000),
                    "MinOnTimePct": float(row.get("MinOnTimePct", 96.0) or 96.0),
                    "MaxIncidentThreshold": int(row.get("MaxIncidentThreshold", 1) or 1),
                }
    return records, targets


def transform_records(
    raw_records: list[dict[str, Any]],
    branch_targets: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Apply deterministic business transformations and risk classification to every row."""
    targets = branch_targets or DEFAULT_TARGETS
    transformed: list[dict[str, Any]] = []

    for r in raw_records:
        branch = str(r.get("Branch", "Unknown")).strip()
        target = targets.get(branch, {"Region": str(r.get("Region", "General")), "MinOnTimePct": 96.0, "MaxIncidentThreshold": 1})

        units = max(int(float(r.get("UnitsHandled", 1) or 1)), 1)
        planned = float(r.get("PlannedBudgetUSD", 0) or 0)
        actual = float(r.get("ActualSpendUSD", 0) or 0)
        on_time = float(r.get("OnTimeDeliveryPct", 100.0) or 0)
        incidents = int(float(r.get("IncidentCount", 0) or 0))

        variance_usd = round(actual - planned, 2)
        variance_pct = round((variance_usd / planned) * 100.0, 2) if planned > 0 else 0.0
        cost_per_unit = round(actual / units, 2)

        min_on_time = float(target.get("MinOnTimePct", 96.0))
        max_inc = int(target.get("MaxIncidentThreshold", 1))

        # Weighted 0-100 compliance score
        sla_penalty = max(0.0, (min_on_time - on_time) * 4.0)
        budget_penalty = max(0.0, variance_pct * 1.5)
        incident_penalty = incidents * 14.0
        compliance_score = round(max(0.0, min(100.0, 100.0 - sla_penalty - budget_penalty - incident_penalty)), 1)

        if incidents >= 2 or on_time < (min_on_time - 3.0) or variance_pct > 12.0:
            risk_tier = "RED"
        elif incidents > max_inc or on_time < min_on_time or variance_pct > 5.0:
            risk_tier = "AMBER"
        else:
            risk_tier = "GREEN"

        transformed.append({
            "CaptureId": str(r.get("CaptureId", "")),
            "CaptureDate": str(r.get("CaptureDate", ""))[:10],
            "Branch": branch,
            "Region": str(r.get("Region") or target.get("Region", "General")),
            "AssetUnitId": str(r.get("AssetUnitId", "")),
            "Category": str(r.get("Category", "Cold-Chain Fleet")),
            "UnitsHandled": units,
            "PlannedBudgetUSD": round(planned, 2),
            "ActualSpendUSD": round(actual, 2),
            "BudgetVarianceUSD": variance_usd,
            "BudgetVariancePct": variance_pct,
            "CostPerUnitUSD": cost_per_unit,
            "OnTimeDeliveryPct": round(on_time, 1),
            "MinOnTimeTargetPct": min_on_time,
            "IncidentCount": incidents,
            "ComplianceScore": compliance_score,
            "RiskTier": risk_tier,
            "Notes": str(r.get("Notes", "")),
            "CapturedBy": str(r.get("CapturedBy", "anonymous")),
        })

    return transformed


def build_summary(transformed: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate KPI cards and per-branch rollups for the live report tab."""
    if not transformed:
        return {
            "total_records": 0,
            "total_units": 0,
            "total_planned_usd": 0.0,
            "total_actual_usd": 0.0,
            "net_variance_usd": 0.0,
            "avg_on_time_pct": 0.0,
            "avg_compliance_score": 0.0,
            "risk_counts": {"GREEN": 0, "AMBER": 0, "RED": 0},
            "by_branch": [],
        }

    df = pd.DataFrame(transformed)
    risk_counts = {
        tier: int((df["RiskTier"] == tier).sum())
        for tier in ("GREEN", "AMBER", "RED")
    }
    branch_groups = (
        df.groupby("Branch", as_index=False)
        .agg(
            Records=("CaptureId", "count"),
            Units=("UnitsHandled", "sum"),
            PlannedUSD=("PlannedBudgetUSD", "sum"),
            ActualUSD=("ActualSpendUSD", "sum"),
            AvgOnTimePct=("OnTimeDeliveryPct", "mean"),
            AvgCompliance=("ComplianceScore", "mean"),
            Incidents=("IncidentCount", "sum"),
        )
    )
    branch_groups["AvgOnTimePct"] = branch_groups["AvgOnTimePct"].round(1)
    branch_groups["AvgCompliance"] = branch_groups["AvgCompliance"].round(1)

    return {
        "total_records": int(len(df)),
        "total_units": int(df["UnitsHandled"].sum()),
        "total_planned_usd": round(float(df["PlannedBudgetUSD"].sum()), 2),
        "total_actual_usd": round(float(df["ActualSpendUSD"].sum()), 2),
        "net_variance_usd": round(float(df["BudgetVarianceUSD"].sum()), 2),
        "avg_on_time_pct": round(float(df["OnTimeDeliveryPct"].mean()), 1),
        "avg_compliance_score": round(float(df["ComplianceScore"].mean()), 1),
        "risk_counts": risk_counts,
        "by_branch": branch_groups.to_dict(orient="records"),
    }
