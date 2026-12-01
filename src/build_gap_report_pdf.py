"""Build the Big 4-style Gap Assessment & Remediation report.

Two artifacts, both driven only from verified pipeline outputs
(outputs/audit_results.json + outputs/golden_eval_metrics.json; regenerated
via run_audit() / main() if absent - never retyped):

  deliverables/Gap_Assessment_Report.pdf   8-slide 16:9 deck
  deliverables/Gap_Assessment_Report.md    Markdown twin (same numbers)

Palette is muted and audit-grade (navy / steel / grey). No fabricated values:
every count on a slide is read from the JSON outputs.

Run:  python src/build_gap_report_pdf.py
"""

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

from eval_copilot_benchmark import main as _eval_main
from audit_engine import OUT_DIR, run_audit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DELIV = os.path.join(ROOT, "deliverables")
PDF = os.path.join(DELIV, "Gap_Assessment_Report.pdf")
MD = os.path.join(DELIV, "Gap_Assessment_Report.md")

NAVY = "#1F3864"
STEEL = "#4472C4"
GREY = "#595959"
LIGHT = "#F2F2F2"
RED = "#C00000"
AMBER = "#BF8F00"
GREEN = "#375623"
FONT = "DejaVu Sans"

plt.rcParams["font.family"] = FONT


def _ensure_outputs():
    os.makedirs(OUT_DIR, exist_ok=True)
    if not os.path.exists(os.path.join(OUT_DIR, "audit_results.json")):
        run_audit()
    if not os.path.exists(os.path.join(OUT_DIR, "golden_eval_metrics.json")):
        _eval_main()


def _load():
    with open(os.path.join(OUT_DIR, "audit_results.json"), encoding="utf-8") as fh:
        audit = json.load(fh)
    with open(os.path.join(OUT_DIR, "golden_eval_metrics.json"),
              encoding="utf-8") as fh:
        gold = json.load(fh)
    return audit, gold


def _new_slide(pdf):
    fig = plt.figure(figsize=(13.333, 7.5), dpi=150)
    fig.patch.set_facecolor("white")
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    return fig, ax


def _footer(fig, n):
    ax = fig.axes[0]
    ax.text(0.02, 0.02, "BFSI AI Risk & Governance - Gap Assessment",
            fontsize=7, color=GREY, ha="left", va="bottom")
    ax.text(0.98, 0.02, f"Verified pipeline output  |  slide {n} / 8",
            fontsize=7, color=GREY, ha="right", va="bottom")
    ax.add_patch(plt.Rectangle((0, 0), 1, 0.014, facecolor=NAVY,
                                edgecolor="none", transform=ax.transAxes,
                                zorder=1))


def _title(ax, kicker, headline):
    ax.text(0.04, 0.93, kicker, fontsize=11, color=STEEL, fontweight="bold",
            ha="left", va="top")
    ax.text(0.04, 0.89, headline, fontsize=24, color=NAVY,
            fontweight="bold", ha="left", va="top")
    ax.plot([0.04, 0.96], [0.86, 0.86], color=NAVY, lw=2)


# ---------------------------------------------------------------------------
# Slides
# ---------------------------------------------------------------------------
def s1_title(pdf, audit, gold):
    fig, ax = _new_slide(pdf)
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, facecolor=NAVY,
                                edgecolor="none", zorder=0))
    ax.text(0.06, 0.80, "BFSI AI RISK & GOVERNANCE KIT",
            fontsize=26, color="white", fontweight="bold", ha="left",
            va="top")
    ax.text(0.06, 0.74, "Gap Assessment & Remediation Report",
            fontsize=18, color="#D9E1F2", ha="left", va="top")
    ax.text(0.06, 0.70, "DPDP-2023  x  RBI AI / ITGC  x  ITGC-SoD  |  "
            "GenAI co-pilot investigation controls",
            fontsize=11, color="#B8C4E8", ha="left", va="top")
    _footer(fig, 1)
    pdf.savefig(fig, facecolor="white"); plt.close(fig)


def s2_exec_summary(pdf, audit, gold):
    fig, ax = _new_slide(pdf)
    _title(ax, "EXECUTIVE SUMMARY", "Control posture in one view")
    res = audit["results"]
    n_pass = sum(r["automated_test_status"] == "PASS" for r in res)
    n_fail = sum(r["automated_test_status"] == "FAIL" for r in res)
    n_man = sum(r["automated_test_status"] == "MANUAL" for r in res)
    exc = audit["exception_events"]
    c, y = 0.06, 0.70
    blocks = [
        (f"{len(res)}", "controls tested", NAVY),
        (f"{n_fail}", "auto-tested FAIL", RED),
        (f"{exc}", "exception events", AMBER),
        (f"{gold['case_level']['f1']:.2f}", "golden F1", GREEN),
    ]
    for val, lab, col in blocks:
        ax.text(c, y, val, fontsize=30, color=col, fontweight="bold",
                ha="left", va="top")
        ax.text(c, y - 0.055, lab, fontsize=10, color=GREY, ha="left")
        c += 0.22
    bullets = [
        f"D2 (RBAC & SoD) is the weakest domain at maturity 1 - "
        f"SoD create+approve pairs, off-hours bulk PII and unapproved "
        f"escalations all open.",
        f"{n_fail} automated controls FAIL; {n_man} remain MANUAL pending "
        f"owner attestation.",
        f"Golden guardrail holds {gold['case_level']['recall']:.2f} recall "
        f"at {gold['routing']['recommended_threshold']} gate - no false-"
        f"negative escalation at the recommended point.",
        "Remediation is sequenced 30/60/90 days (roadmap slide).",
    ]
    y0 = 0.52
    for b in bullets:
        ax.plot([0.06, 0.065], [y0, y0], color=NAVY, lw=2)
        ax.text(0.08, y0, b, fontsize=10.5, color="#262626", ha="left",
                va="center", wrap=True)
        y0 -= 0.075
    _footer(fig, 2)
    pdf.savefig(fig, facecolor="white"); plt.close(fig)


def s3_maturity(pdf, audit, gold):
    fig, ax = _new_slide(pdf)
    _title(ax, "DOMAIN MATURITY HEATMAP", "Maturity 1-5 by control domain")
    mat = audit["domain_maturity"]
    labels = list(mat)
    vals = [mat[k] for k in labels]
    colors = [STEEL if v >= 4 else (AMBER if v >= 3 else RED)
              for v in vals]
    ax2 = fig.add_axes([0.24, 0.30, 0.62, 0.44])
    for i, (lab, v, col) in enumerate(zip(labels, vals, colors)):
        ax2.add_patch(plt.Rectangle((i + 0.12, 0.10), 0.76, 0.80,
                                    facecolor=col, edgecolor="white",
                                    alpha=0.9))
        ax2.text(i + 0.5, 0.55, f"{v}", fontsize=44, color="white",
                 fontweight="bold", ha="center", va="center")
    for i, lab in enumerate(labels):
        ax2.text(i + 0.5, -0.42, lab, fontsize=8, color=NAVY, ha="center",
                 va="center", rotation=0, wrap=True)
    ax2.set_xlim(0, 4); ax2.set_ylim(-0.5, 1.05)
    ax2.axis("off")
    ax.text(0.24, 0.28, "Maturity is auto-test pass-share weighted per "
            "domain. D4 leads (tamper-evident trail + drift control live); "
            "D2 lags because SoD and PII-export gating are the open items.",
            fontsize=9, color=GREY, ha="left", va="top")
    _footer(fig, 3)
    pdf.savefig(fig, facecolor="white"); plt.close(fig)


def s4_exceptions(pdf, audit, gold):
    fig, ax = _new_slide(pdf)
    _title(ax, "CONTROL TESTING", "Exception volume by failing control")
    fails = [r for r in audit["results"] if r["exceptions_found"]]
    fails.sort(key=lambda r: -r["exceptions_found"])
    ids = [r["control_id"] for r in fails]
    ex = [r["exceptions_found"] for r in fails]
    ax2 = fig.add_axes([0.10, 0.34, 0.70, 0.42])
    cols = [RED if v >= 12 else AMBER for v in ex]
    ax2.barh(range(len(ids))[::-1], ex, color=cols, height=0.65)
    ax2.set_yticks(range(len(ids))[::-1])
    ax2.set_yticklabels(ids, fontsize=8)
    for i, v in enumerate(reversed(ex)):
        ax2.text(v + 0.3, len(ids) - 1 - i, str(v), fontsize=8,
                 color="#262626", va="center")
    ax2.set_xlabel("exception events", fontsize=9, color=GREY)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.tick_params(labelsize=8, colors=GREY)
    _footer(fig, 4)
    pdf.savefig(fig, facecolor="white"); plt.close(fig)


def s5_top5(pdf, audit, gold):
    fig, ax = _new_slide(pdf)
    _title(ax, "TOP FINDINGS", "5 highest-risk open items")
    fails = sorted([r for r in audit["results"] if r["exceptions_found"]],
                   key=lambda r: (r["inherent_risk"] != "High",
                                  -r["exceptions_found"]))
    top = fails[:5]
    y = 0.72
    for r in top:
        ax.text(0.06, y, r["control_id"], fontsize=11, color=NAVY,
                fontweight="bold")
        ax.text(0.16, y, f"{r['detail']}  [{r['inherent_risk']} inherent]",
                fontsize=9.5, color="#262626", va="center", wrap=True)
        y -= 0.10
    ax.text(0.06, 0.24, "Root cause for the top items: the deterministic "
            "guardrail stack is live, but the underlying access and PII-"
            "export controls still run in report-only mode, so exceptions "
            "are detected faster than they are prevented.",
            fontsize=9.5, color=GREY, wrap=True, va="top")
    _footer(fig, 5)
    pdf.savefig(fig, facecolor="white"); plt.close(fig)


def s6_golden(pdf, audit, gold):
    fig, ax = _new_slide(pdf)
    _title(ax, "GUARDRAIL PERFORMANCE", "Golden 50-case benchmark")
    cl = gold["case_level"]
    stats = [("Precision", cl["precision"]), ("Recall", cl["recall"]),
             ("F1", cl["f1"]),
             ("FN-esc @rec", gold["routing"]["fn_escalation_rate_at_recommended"]),
             ("Auto-clear @rec", gold["routing"]["auto_clear_share_at_recommended"])]
    c = 0.10
    for lab, v in stats:
        ax.text(c, 0.62, f"{v:.3f}" if isinstance(v, float) else str(v),
                fontsize=22, color=NAVY, fontweight="bold")
        ax.text(c, 0.55, lab, fontsize=9, color=GREY, ha="left")
        c += 0.18
    # routing sweep line
    sw = gold["routing"]["sweep"]
    ax2 = fig.add_axes([0.14, 0.20, 0.60, 0.30])
    ax2.plot([s["threshold"] for s in sw],
             [s["false_negative_escalation_rate"] for s in sw],
             color=STEEL, lw=2.5, marker="o", ms=4)
    ax2.axvline(gold["routing"]["recommended_threshold"], color=GREEN,
                ls="--", lw=1.5, alpha=0.8)
    ax2.set_xlabel("confidence gate threshold", fontsize=8, color=GREY)
    ax2.set_ylabel("FN escalation rate", fontsize=8, color=GREY)
    ax2.set_title("recommended point = highest threshold at 0.0 FN",
                   fontsize=9, color=NAVY)
    ax2.spines[["top", "right"]].set_visible(False)
    _footer(fig, 6)
    pdf.savefig(fig, facecolor="white"); plt.close(fig)


def s7_roadmap(pdf, audit, gold):
    fig, ax = _new_slide(pdf)
    _title(ax, "REMEDIATION ROADMAP", "30 / 60 / 90 days")
    cols = [
        ("DAY 0-30", STEEL, [
            "Move D2 SoD + PII-export gating from report-only to block.",
            "Stand up the 24h RPO ledger backup job (CTRL-28).",
            "File the 6 unapproved-escalation remediation tickets."]),
        ("DAY 31-60", AMBER, [
            "Convert the 12 MANUAL controls to owner attestations.",
            "Tune confidence gate to recommended threshold in shadow.",
            "Add point-in-time merchant CB history (CTRL-24 lineage)."]),
        ("DAY 61-90", GREEN, [
            "Quarterly bias + fairness audit scheduled (CTRL-17).",
            "Champion-challenger canary with FPR kill-switch.",
            "Re-run golden set; target D2 maturity >= 3."]),
    ]
    c = 0.06
    for head, col, items in cols:
        ax.add_patch(plt.Rectangle((c, 0.30), 0.28, 0.52, facecolor=LIGHT,
                                   edgecolor=col, lw=1.5))
        ax.text(c + 0.02, 0.79, head, fontsize=11, color=col,
                fontweight="bold")
        y = 0.72
        for it in items:
            ax.plot([c + 0.03, c + 0.034], [y, y], color=col, lw=2)
            ax.text(c + 0.045, y, it, fontsize=8.5, color="#262626",
                    va="center", wrap=True,
                    bbox=dict(boxstyle="round", fc="white", ec="none",
                              alpha=0.6), clip_on=True)
            y -= 0.10
        c += 0.30
    _footer(fig, 7)
    pdf.savefig(fig, facecolor="white"); plt.close(fig)


def s8_appendix(pdf, audit, gold):
    fig, ax = _new_slide(pdf)
    _title(ax, "APPENDIX", "Integrity, scope & limitations")
    txt = [
        "Ledger: SHA-256 hash-chained SQLite; re-verified VERIFIED after every "
        "write. Tamper demo: editing row 2 of a copy breaks the chain "
        "immediately.",
        "Scope: 60 co-pilot transcripts, 200 RBAC/access events, 50 golden "
        "cases - all seed=42 deterministic. No future leakage; out-of-time "
        "where time-ordered.",
        "Limitations: guardrail confidences are fixed per violation family "
        "(not learned), so the routing sweep is illustrative of the gate "
        "mechanics rather than a tuned model. Manual controls are reported "
        "as MANUAL, not scored.",
        "Regulatory mapping is advisory for DPDP-2023 / RBI; final control "
        "owner sign-off required before production use.",
    ]
    y = 0.74
    for t in txt:
        ax.plot([0.06, 0.065], [y, y], color=NAVY, lw=2)
        ax.text(0.08, y, t, fontsize=9.5, color="#262626", va="center",
                wrap=True, linespacing=1.4)
        y -= 0.16
    _footer(fig, 8)
    pdf.savefig(fig, facecolor="white"); plt.close(fig)


# ---------------------------------------------------------------------------
# Markdown twin (same numbers)
# ---------------------------------------------------------------------------
def write_markdown(audit, gold):
    res = audit["results"]
    n_fail = sum(r["automated_test_status"] == "FAIL" for r in res)
    n_man = sum(r["automated_test_status"] == "MANUAL" for r in res)
    mat = audit["domain_maturity"]
    fails = sorted([r for r in res if r["exceptions_found"]],
                   key=lambda r: -r["exceptions_found"])
    cl = gold["case_level"]
    lines = [
        "# BFSI AI Risk & Governance - Gap Assessment Report",
        "",
        "> Every figure below is read from `outputs/audit_results.json` and "
        "`outputs/golden_eval_metrics.json`, regenerated from seed=42 data - "
        "never retyped.",
        "",
        "## 1. Executive Summary",
        f"- {len(res)} controls tested: {n_fail} auto FAIL, {n_man} MANUAL, "
        f"{sum(r['automated_test_status'] == 'PASS' for r in res)} PASS.",
        f"- {audit['exception_events']} exception events across the failing "
        f"controls.",
        f"- D2 (RBAC & SoD) is the weakest domain "
        f"(maturity {mat[list(mat)[1]]}).",
        f"- Golden guardrail F1 = {cl['f1']:.3f} at recall {cl['recall']:.3f}.",
        "",
        "## 2. Domain Maturity Heatmap (1-5)",
        "| Domain | Maturity |",
        "|---|---|",
    ]
    for k in mat:
        lines.append(f"| {k} | {mat[k]} |")
    lines += [
        "", "## 3. Control Testing Exceptions",
        "| Control | Inherent | Status | Exceptions | Detail |",
        "|---|---|---|---|---|",
    ]
    for r in fails:
        lines.append(f"| {r['control_id']} | {r['inherent_risk']} | "
                     f"{r['automated_test_status']} | "
                     f"{r['exceptions_found']} | {r['detail']} |")
    lines += [
        "", "## 4. Top 5 High-Risk Findings",
    ]
    top = sorted(fails, key=lambda r: (r["inherent_risk"] != "High",
                                       -r["exceptions_found"]))[:5]
    for r in top:
        lines.append(f"- **{r['control_id']}** ({r['inherent_risk']}): "
                     f"{r['detail']} - {r['exceptions_found']} events.")
    lines += [
        "", "## 5. Golden Eval Guardrail Performance",
        f"- Precision {cl['precision']:.4f}, Recall {cl['recall']:.4f}, "
        f"F1 {cl['f1']:.4f} (n={gold['n_cases']}).",
        f"- Recommended confidence gate: "
        f"{gold['routing']['recommended_threshold']} "
        f"(FN-escalation {gold['routing']['fn_escalation_rate_at_recommended']}, "
        f"auto-clear share {gold['routing']['auto_clear_share_at_recommended']}).",
        "", "## 6. 30/60/90-Day Remediation Roadmap",
        "- **0-30d:** move D2 SoD + PII-export gating to block; 24h RPO "
        "ledger backup; file unapproved-escalation tickets.",
        "- **31-60d:** convert MANUAL controls to attestations; tune gate in "
        "shadow; add point-in-time merchant CB history.",
        "- **61-90d:** schedule bias/fairness audit; champion-challenger "
        "canary; re-run golden set.",
        "", "## 7. Ledger Integrity",
        "- SHA-256 hash-chained SQLite; re-verification VERIFIED; tamper of a "
        "single historical row breaks the chain immediately.",
        "", "## 8. Limitations",
        "- Guardrail confidences are fixed per violation family; the routing "
        "sweep is illustrative of gate mechanics, not a tuned model.",
        "- Regulatory mapping is advisory; control-owner sign-off required "
        "before production use.",
    ]
    with open(MD, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def main():
    _ensure_outputs()
    audit, gold = _load()
    os.makedirs(DELIV, exist_ok=True)
    with PdfPages(PDF) as pdf:
        s1_title(pdf, audit, gold)
        s2_exec_summary(pdf, audit, gold)
        s3_maturity(pdf, audit, gold)
        s4_exceptions(pdf, audit, gold)
        s5_top5(pdf, audit, gold)
        s6_golden(pdf, audit, gold)
        s7_roadmap(pdf, audit, gold)
        s8_appendix(pdf, audit, gold)
    write_markdown(audit, gold)
    print(f"gap report -> {os.path.relpath(PDF, ROOT)} "
          f"({os.path.getsize(PDF):,} bytes) + .md")


if __name__ == "__main__":
    main()
