"""Build the Risk & Control Matrix workbook (Big 4 RCM style).

Reads the 28-control registry (single source of truth in audit_engine.py)
and the runtime audit results (outputs/audit_results.json - regenerated via
run_audit() if absent), and writes a two-tab workbook:

  Tab 1  Risk_Control_Matrix
    28 controls, CTRL-01..CTRL-28 across the four domains. Residual_Risk is
    a live Excel formula driven from Inherent_Risk + Automated_Test_Status -
    not a hardcoded value - so the matrix re-scores itself if a control's
    test status changes.

  Tab 2  Executive_Summary_Dashboard
    Live COUNTIFS / SUMIFS metrics across domains: control counts,
    PASS/FAIL/MANUAL splits, exception volumes, and residual-High exposure.

Run:  python src/build_rcm_workbook.py
Output: deliverables/BFSI_AI_Risk_Control_Matrix_RCM.xlsx
"""

import json
import os

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from audit_engine import CONTROL_REGISTRY, OUT_DIR, run_audit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DELIV_DIR = os.path.join(ROOT, "deliverables")
RESULTS = os.path.join(OUT_DIR, "audit_results.json")
OUT_XLSX = os.path.join(
    DELIV_DIR, "BFSI_AI_Risk_Control_Matrix_RCM.xlsx")

# Palette (Big 4 - muted, audit-grade, no bright accents)
NAVY = "1F3864"
STEEL = "4472C4"
LIGHT = "D9E1F2"
GREY = "F2F2F2"
RED = "C00000"
AMBER = "BF8F00"
GREEN = "375623"


def _result_by_id() -> dict:
    if not os.path.exists(RESULTS):
        run_audit()
    with open(RESULTS, encoding="utf-8") as fh:
        data = json.load(fh)
    return {r["control_id"]: r for r in data["results"]}


def _domain_summary() -> dict:
    if not os.path.exists(RESULTS):
        return {}
    with open(RESULTS, encoding="utf-8") as fh:
        return json.load(fh).get("domain_maturity", {})


# ---------------------------------------------------------------------------
# Tab 1: Risk_Control_Matrix
# ---------------------------------------------------------------------------
def build_matrix(wb: Workbook, res: dict) -> None:
    ws = wb.active
    ws.title = "Risk_Control_Matrix"
    ws.sheet_properties.tabColor = NAVY

    headers = ["Control_ID", "Domain", "Regulatory_Mapping", "Risk_Statement",
               "Control_Objective", "Control_Type", "Execution", "Frequency",
               "Control_Owner", "Test_Procedure", "Automated_Test_Status",
               "Exceptions_Found", "Inherent_Risk", "Residual_Risk"]
    widths = [12, 30, 26, 40, 40, 14, 12, 14, 16, 44, 16, 12, 12, 12]
    for i, (h, w) in enumerate(zip(headers, widths), start=1):
        c = ws.cell(row=1, column=i, value=h)
        c.font = Font(bold=True, color="FFFFFF", size=10)
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center",
                                wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[1].height = 30
    ws.freeze_panes = "A2"

    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    status_fill = {"PASS": "E2EFDA", "FAIL": "FBE2E5", "MANUAL": "FFF2CC"}

    for idx, c in enumerate(CONTROL_REGISTRY, start=2):
        r = res[c["control_id"]]
        row = [c["control_id"], c["domain"], c["regulatory_mapping"],
               c["risk_statement"], c["control_objective"], c["control_type"],
               c["execution"], c["frequency"], c["control_owner"],
               c["test_procedure"], r["automated_test_status"],
               r["exceptions_found"], c["inherent_risk"]]
        # N = Residual_Risk live formula: FAIL drops High->High and
        # Medium->Medium; MANUAL lifts a High control one notch to Medium;
        # PASS clears everything below High to Low. (Live, not hardcoded.)
        row.append(
            '=IF(M{r}="High",IF(K{r}="FAIL","High",'
            'IF(K{r}="MANUAL","Medium","Low")),'
            'IF(M{r}="Medium",IF(K{r}="FAIL","Medium","Low"),"Low"))'
            .format(r=idx))
        for col, val in enumerate(row, start=1):
            cell = ws.cell(row=idx, column=col, value=val)
            cell.border = border
            cell.alignment = Alignment(vertical="top", wrap_text=(col in
                                                                 (3, 4, 5, 10)))
            cell.font = Font(size=9)
            if col == 11:  # status colour
                cell.fill = PatternFill("solid", fgColor=status_fill[val])
                cell.font = Font(size=9, bold=True,
                                 color=({"PASS": GREEN, "FAIL": RED,
                                         "MANUAL": AMBER})[val])
                cell.alignment = Alignment(horizontal="center", vertical="top")
            if col in (6, 7, 8, 11, 12, 13, 14):
                cell.alignment = Alignment(horizontal="center", vertical="top",
                                            wrap_text=(col in (11,)))
        ws.row_dimensions[idx].height = 42

    # legend row
    lr = len(CONTROL_REGISTRY) + 3
    ws.cell(row=lr, column=1, value="Residual_Risk formula: "
            'IF(Inherent="High", IF(status=FAIL,"High",IF(status=MANUAL,'
            '"Medium","Low")), IF(Inherent="Medium",IF(status=FAIL,"Medium",'
            '"Low"),"Low"))').font = Font(size=8, italic=True, color="808080")


# ---------------------------------------------------------------------------
# Tab 2: Executive_Summary_Dashboard  (live COUNTIFS / SUMIFS)
# ---------------------------------------------------------------------------
def build_dashboard(wb: Workbook) -> None:
    ws = wb.create_sheet("Executive_Summary_Dashboard")
    ws.sheet_properties.tabColor = STEEL
    m = "Risk_Control_Matrix"
    maturity = _domain_summary()

    ws.merge_cells("A1:G1")
    t = ws["A1"]
    t.value = "BFSI AI Risk & Governance - Executive Control Dashboard"
    t.font = Font(bold=True, size=14, color="FFFFFF")
    t.fill = PatternFill("solid", fgColor=NAVY)
    t.alignment = Alignment(horizontal="left", vertical="center")
    ws.row_dimensions[1].height = 26

    # KPI block
    ws["A3"] = "Metric"
    ws["B3"] = "Value"
    for c in ("A3", "B3"):
        ws[c].font = Font(bold=True, color="FFFFFF")
        ws[c].fill = PatternFill("solid", fgColor=STEEL)
    kpis = [
        ("Total controls", f"=COUNTA({m}!A2:A29)"),
        ("Controls FAIL (auto-tested)",
         f'=COUNTIF({m}!K2:K29,"FAIL")'),
        ("Controls PASS (auto-tested)",
         f'=COUNTIF({m}!K2:K29,"PASS")'),
        ("Controls MANUAL (pending)",
         f'=COUNTIF({m}!K2:K29,"MANUAL")'),
        ("Total exception events",
         f"=SUM(L2:L29)"),
        ("Residual-HIGH risk controls",
         f'=COUNTIF({m}!N2:N29,"High")'),
        ("Residual-MEDIUM risk controls",
         f'=COUNTIF({m}!N2:N29,"Medium")'),
    ]
    r = 4
    for label, formula in kpis:
        ws.cell(row=r, column=1, value=label).font = Font(size=10, bold=True)
        v = ws.cell(row=r, column=2, value=formula)
        v.font = Font(size=10, bold=True)
        v.alignment = Alignment(horizontal="center")
        r += 1

    # Domain table with live per-domain COUNTIFS / SUMIFS
    domains = sorted({c["domain"] for c in CONTROL_REGISTRY})
    hdr = ["Domain", "Controls", "PASS", "FAIL", "MANUAL", "Exceptions",
           "Maturity (1-5)"]
    base = r + 1
    for col, h in enumerate(hdr, start=1):
        c = ws.cell(row=base, column=col, value=h)
        c.font = Font(bold=True, color="FFFFFF", size=10)
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(horizontal="center", vertical="center",
                                wrap_text=True)
    thin = Side(style="thin", color="BFBFBF")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    for i, dom in enumerate(domains, start=base + 1):
        mat = maturity.get(dom, "n/a")
        vals = [
            dom,
            f'=COUNTIF({m}!$B$2:$B$29,$A{i})',
            f'=COUNTIFS({m}!$B$2:$B$29,$A{i},{m}!$K$2:$K$29,"PASS")',
            f'=COUNTIFS({m}!$B$2:$B$29,$A{i},{m}!$K$2:$K$29,"FAIL")',
            f'=COUNTIFS({m}!$B$2:$B$29,$A{i},{m}!$K$2:$K$29,"MANUAL")',
            f'=SUMIFS({m}!$L$2:$L$29,{m}!$B$2:$B$29,$A{i})',
            mat,
        ]
        for col, val in enumerate(vals, start=1):
            cell = ws.cell(row=i, column=col, value=val)
            cell.border = border
            cell.font = Font(size=10, bold=(col == 1))
            cell.alignment = Alignment(vertical="center",
                                        horizontal="center" if col > 1 else "left",
                                        wrap_text=(col == 1))
        ws.row_dimensions[i].height = 30
    for col, w in zip("ABCDEFG", [34, 10, 8, 8, 10, 12, 14]):
        ws.column_dimensions[col].width = w


def main() -> None:
    os.makedirs(DELIV_DIR, exist_ok=True)
    res = _result_by_id()
    wb = Workbook()
    build_matrix(wb, res)
    build_dashboard(wb)
    wb.save(OUT_XLSX)
    n_fail = sum(1 for r in res.values() if r["automated_test_status"] == "FAIL")
    n_exc = sum(r["exceptions_found"] for r in res.values())
    print(f"RCM workbook written -> {os.path.relpath(OUT_XLSX, ROOT)}")
    print(f"  28 controls; {n_fail} FAIL; {n_exc} exception events; "
          f"2 tabs (matrix + live COUNTIFS/SUMIFS dashboard)")


if __name__ == "__main__":
    main()
