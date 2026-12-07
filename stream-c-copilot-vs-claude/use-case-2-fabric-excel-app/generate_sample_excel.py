"""
Generates the synthetic, anonymized multi-branch operational Excel workbook for Stream C Use Case 2:
    data/contoso_fleet_depot_operations.xlsx

Worksheets:
  1. Monthly_Captures — 18 operational intake rows across 5 branches (units, budget, actual spend, on-time %, incidents)
  2. Branch_Targets   — Per-branch monthly budget, minimum on-time SLA %, and incident threshold
  3. Executive_Rollup — Legacy Excel formulas demonstrating manual rollups replaced by the Fabric app

Run:
    uv run --with openpyxl python stream-c-copilot-vs-claude/use-case-2-fabric-excel-app/generate_sample_excel.py
"""

from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment


def build_excel(output_path: Path) -> None:
    wb = openpyxl.Workbook()

    header_fill = PatternFill(start_color="164B51", end_color="164B51", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")

    # Sheet 1: Monthly_Captures
    ws1 = wb.active
    ws1.title = "Monthly_Captures"
    headers1 = [
        "CaptureId", "CaptureDate", "Branch", "Region", "AssetUnitId",
        "Category", "UnitsHandled", "PlannedBudgetUSD", "ActualSpendUSD",
        "OnTimeDeliveryPct", "IncidentCount", "Notes", "CapturedBy",
    ]
    ws1.append(headers1)
    for col_idx in range(1, len(headers1) + 1):
        c = ws1.cell(row=1, column=col_idx)
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center")

    rows1 = [
        ("CAP-1001", "2026-11-02", "Harbor City Depot",     "Coastal Region",   "FLT-HBC-01", "Cold-Chain Fleet",   4800, 42000, 40800, 98.2, 0, "Routine sterile hospital run",             "ops.lead@contosopharma.onmicrosoft.com"),
        ("CAP-1002", "2026-11-04", "Harbor City Depot",     "Coastal Region",   "FLT-HBC-04", "Cold-Chain Fleet",   4150, 39000, 46200, 91.5, 2, "Reefer unit compressor repair & reroute",  "ops.lead@contosopharma.onmicrosoft.com"),
        ("CAP-1003", "2026-11-05", "Harbor City Depot",     "Coastal Region",   "DEP-HBC-02", "Warehouse Intake",   6200, 35000, 34900, 97.6, 0, "Peak weekly inbound pallet intake",        "warehouse@contosopharma.onmicrosoft.com"),
        ("CAP-1004", "2026-11-06", "Metro Central Hub",     "Central Region",   "FLT-MTC-07", "Cold-Chain Fleet",   7400, 61000, 59400, 98.8, 0, "Metro hospital replenishment cycle",       "central.ops@contosopharma.onmicrosoft.com"),
        ("CAP-1005", "2026-11-08", "Metro Central Hub",     "Central Region",   "FLT-MTC-09", "Express Van",        5100, 45000, 51300, 93.4, 1, "Emergency split-shipment overtime",        "central.ops@contosopharma.onmicrosoft.com"),
        ("CAP-1006", "2026-11-09", "Metro Central Hub",     "Central Region",   "DEP-MTC-03", "Cold Storage Ops",   8900, 54000, 53100, 99.1, 0, "Automated dock telemetry normal",          "central.ops@contosopharma.onmicrosoft.com"),
        ("CAP-1007", "2026-11-11", "Bayview Sterile Depot", "Southern Region",  "FLT-BYV-02", "Cold-Chain Fleet",   3600, 32000, 31200, 97.9, 0, "Fill-finish outbound batch transfer",      "bayview.ops@contosopharma.onmicrosoft.com"),
        ("CAP-1008", "2026-11-12", "Bayview Sterile Depot", "Southern Region",  "FLT-BYV-05", "Cold-Chain Fleet",   3400, 31000, 36900, 89.8, 2, "Logger calibration hold & alternate van",  "bayview.ops@contosopharma.onmicrosoft.com"),
        ("CAP-1009", "2026-11-14", "Bayview Sterile Depot", "Southern Region",  "DEP-BYV-01", "Warehouse Intake",   5300, 29000, 28750, 98.4, 0, "Quarterly sterile stock reconciliation",   "bayview.ops@contosopharma.onmicrosoft.com"),
        ("CAP-1010", "2026-11-15", "Southern Coast Hub",    "Southern Region",  "FLT-SCT-03", "Ambient Fleet",      6100, 28000, 26900, 99.0, 0, "Regional pharmacy network loop",           "coastal.ops@contosopharma.onmicrosoft.com"),
        ("CAP-1011", "2026-11-17", "Southern Coast Hub",    "Southern Region",  "FLT-SCT-06", "Cold-Chain Fleet",   4400, 36000, 35400, 97.4, 0, "On-schedule clinical deliveries",          "coastal.ops@contosopharma.onmicrosoft.com"),
        ("CAP-1012", "2026-11-19", "Southern Coast Hub",    "Southern Region",  "DEP-SCT-02", "Cold Storage Ops",   5900, 33000, 34800, 95.8, 1, "Backup generator maintenance test",        "coastal.ops@contosopharma.onmicrosoft.com"),
        ("CAP-1013", "2026-11-20", "WestPort Gateway",      "West Region",   "FLT-WPT-11", "Cold-Chain Fleet",   8200, 72000, 70500, 98.6, 0, "Cross-region hospital dispatch",        "west.logistics@contosopharma.onmicrosoft.com"),
        ("CAP-1014", "2026-11-22", "WestPort Gateway",      "West Region",   "FLT-WPT-14", "Cold-Chain Fleet",   7100, 68000, 79500, 90.4, 3, "Customs congestion + thermal excursion",   "west.logistics@contosopharma.onmicrosoft.com"),
        ("CAP-1015", "2026-11-24", "WestPort Gateway",      "West Region",   "DEP-WPT-04", "Warehouse Intake",   9400, 64000, 62800, 98.1, 0, "High-volume biologics clearance",          "west.logistics@contosopharma.onmicrosoft.com"),
        ("CAP-1016", "2026-11-25", "Harbor City Depot",     "Coastal Region",   "FLT-HBC-08", "Express Van",        3900, 34000, 33200, 97.8, 0, "Tier-1 hospital SLA replenishment",        "ops.lead@contosopharma.onmicrosoft.com"),
        ("CAP-1017", "2026-11-27", "Metro Central Hub",     "Central Region",   "FLT-MTC-12", "Cold-Chain Fleet",   6800, 56000, 57900, 95.1, 1, "Peak traffic rerouting surcharge",         "central.ops@contosopharma.onmicrosoft.com"),
        ("CAP-1018", "2026-11-29", "Southern Coast Hub",    "Southern Region",  "FLT-SCT-09", "Cold-Chain Fleet",   4600, 37000, 36100, 98.5, 0, "Month-end cold-chain cycle complete",      "coastal.ops@contosopharma.onmicrosoft.com"),
    ]
    for r in rows1:
        ws1.append(list(r))

    # Sheet 2: Branch_Targets
    ws2 = wb.create_sheet(title="Branch_Targets")
    headers2 = ["Branch", "Region", "MonthlyBudgetCapUSD", "MinOnTimePct", "MaxIncidentThreshold"]
    ws2.append(headers2)
    for col_idx in range(1, len(headers2) + 1):
        c = ws2.cell(row=1, column=col_idx)
        c.fill = header_fill
        c.font = header_font
    targets = [
        ("Harbor City Depot",     "Coastal Region",  160000, 96.0, 1),
        ("Metro Central Hub",     "Central Region",  230000, 96.5, 1),
        ("Bayview Sterile Depot", "Southern Region", 110000, 96.0, 1),
        ("Southern Coast Hub",    "Southern Region", 145000, 96.5, 1),
        ("WestPort Gateway",      "West Region",  220000, 97.0, 1),
    ]
    for t in targets:
        ws2.append(list(t))

    # Sheet 3: Executive_Rollup (legacy manual formulas)
    ws3 = wb.create_sheet(title="Executive_Rollup")
    ws3.append(["Metric", "FormulaValue"])
    ws3["A1"].fill = header_fill
    ws3["A1"].font = header_font
    ws3["B1"].fill = header_fill
    ws3["B1"].font = header_font
    ws3.append(["Total Units Handled", "=SUM(Monthly_Captures!G2:G100)"])
    ws3.append(["Total Planned Budget (USD)", "=SUM(Monthly_Captures!H2:H100)"])
    ws3.append(["Total Actual Spend (USD)", "=SUM(Monthly_Captures!I2:I100)"])
    ws3.append(["Average On-Time Delivery (%)", "=AVERAGE(Monthly_Captures!J2:J100)"])
    ws3.append(["Total Incidents", "=SUM(Monthly_Captures!K2:K100)"])

    for ws in wb.worksheets:
        for col in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in col)
            ws.column_dimensions[col[0].column_letter].width = min(max_len + 4, 38)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(output_path))
    print(f"Generated synthetic operational Excel workbook -> {output_path}")


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "data" / "contoso_fleet_depot_operations.xlsx"
    build_excel(out)
