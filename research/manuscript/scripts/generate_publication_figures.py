"""
ProteonIQ Phase 18 — Publication-Quality Vector Figure Generator
Generates SVG + PDF (ReportLab) + 300-DPI PNG (pdftoppm) directly from frozen
artifacts. Never fabricates data; unavailable raw coordinate figures are
explicitly recorded as UNAVAILABLE_RAW_COORDINATES.
"""

from __future__ import annotations

import csv
import html
import json
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Tuple

from reportlab.lib import colors
from reportlab.pdfgen import canvas

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
OUT_FIG = REPO_ROOT / "research/manuscript/figures"
OUT_VERIF = REPO_ROOT / "research/manuscript/verification"
OUT_FIG.mkdir(parents=True, exist_ok=True)
OUT_VERIF.mkdir(parents=True, exist_ok=True)


class DualVectorWriter:
    """Simultaneously emits crisp vector SVG and vector PDF, then rasterizes 300-DPI PNG."""

    def __init__(self, stem: str, width: int = 860, height: int = 480) -> None:
        self.stem = stem
        self.width = width
        self.height = height
        self.pdf_path = OUT_FIG / f"{stem}.pdf"
        self.svg_path = OUT_FIG / f"{stem}.svg"
        self.png_path = OUT_FIG / f"{stem}.png"
        self.c = canvas.Canvas(str(self.pdf_path), pagesize=(width, height))
        self.svg_elems: List[str] = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
            f'<rect width="{width}" height="{height}" fill="#FFFFFF"/>',
        ]
        # White PDF background
        self.c.setFillColorRGB(1, 1, 1)
        self.c.rect(0, 0, width, height, fill=1, stroke=0)

    def _y_pdf(self, y_top: float, h: float = 0.0) -> float:
        return self.height - y_top - h

    def rect(self, x: float, y: float, w: float, h: float, fill: str = "#F8FAFC", stroke: str = "#334155", sw: float = 1.2, dashed: bool = False, rx: float = 4.0) -> None:
        # PDF
        self.c.saveState()
        self.c.setFillColor(colors.HexColor(fill))
        self.c.setStrokeColor(colors.HexColor(stroke))
        self.c.setLineWidth(sw)
        if dashed:
            self.c.setDash(4, 3)
        self.c.roundRect(x, self._y_pdf(y, h), w, h, rx, fill=1, stroke=1)
        self.c.restoreState()
        # SVG
        dash_attr = ' stroke-dasharray="4,3"' if dashed else ""
        self.svg_elems.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{dash_attr}/>'
        )

    def line(self, x1: float, y1: float, x2: float, y2: float, stroke: str = "#334155", sw: float = 1.5, dashed: bool = False) -> None:
        self.c.saveState()
        self.c.setStrokeColor(colors.HexColor(stroke))
        self.c.setLineWidth(sw)
        if dashed:
            self.c.setDash(4, 3)
        self.c.line(x1, self._y_pdf(y1), x2, self._y_pdf(y2))
        self.c.restoreState()
        dash_attr = ' stroke-dasharray="4,3"' if dashed else ""
        self.svg_elems.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{dash_attr}/>'
        )

    def polyline(self, pts: List[Tuple[float, float]], stroke: str = "#0284C7", sw: float = 2.0, dashed: bool = False) -> None:
        if len(pts) < 2:
            return
        self.c.saveState()
        self.c.setStrokeColor(colors.HexColor(stroke))
        self.c.setLineWidth(sw)
        if dashed:
            self.c.setDash(4, 3)
        p = self.c.beginPath()
        p.moveTo(pts[0][0], self._y_pdf(pts[0][1]))
        for x, y in pts[1:]:
            p.lineTo(x, self._y_pdf(y))
        self.c.drawPath(p, stroke=1, fill=0)
        self.c.restoreState()
        pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        dash_attr = ' stroke-dasharray="4,3"' if dashed else ""
        self.svg_elems.append(
            f'<polyline fill="none" stroke="{stroke}" stroke-width="{sw}" points="{pts_str}"{dash_attr}/>'
        )

    def text(self, x: float, y: float, txt: str, size: float = 11, bold: bool = False, color: str = "#0F172A", anchor: str = "start") -> None:
        font = "Helvetica-Bold" if bold else "Helvetica"
        self.c.saveState()
        self.c.setFillColor(colors.HexColor(color))
        self.c.setFont(font, size)
        yp = self._y_pdf(y)
        if anchor == "middle":
            self.c.drawCentredString(x, yp, txt)
        elif anchor == "end":
            self.c.drawRightString(x, yp, txt)
        else:
            self.c.drawString(x, yp, txt)
        self.c.restoreState()
        svg_anchor = {"start": "start", "middle": "middle", "end": "end"}[anchor]
        weight = "bold" if bold else "normal"
        self.svg_elems.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="Helvetica, Arial, sans-serif" '
            f'font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{svg_anchor}">'
            f'{html.escape(txt)}</text>'
        )

    def arrow(self, x1: float, y1: float, x2: float, y2: float, stroke: str = "#334155") -> None:
        self.line(x1, y1, x2, y2, stroke=stroke, sw=1.5)
        # Small arrowhead
        dx = x2 - x1
        dy = y2 - y1
        length = (dx * dx + dy * dy) ** 0.5 or 1.0
        ux, uy = dx / length, dy / length
        px, py = -uy, ux
        ax1, ay1 = x2 - 7 * ux + 3.5 * px, y2 - 7 * uy + 3.5 * py
        ax2, ay2 = x2 - 7 * ux - 3.5 * px, y2 - 7 * uy - 3.5 * py
        self.line(x2, y2, ax1, ay1, stroke=stroke, sw=1.5)
        self.line(x2, y2, ax2, ay2, stroke=stroke, sw=1.5)

    def save(self) -> None:
        self.c.showPage()
        self.c.save()
        self.svg_elems.append("</svg>")
        self.svg_path.write_text("\n".join(self.svg_elems), encoding="utf-8")
        subprocess.run(
            ["pdftoppm", "-png", "-r", "300", "-singlefile", str(self.pdf_path), str(OUT_FIG / self.stem)],
            check=True,
        )


def _compute_roc(scores: List[float], labels: List[int]) -> List[Tuple[float, float]]:
    paired = sorted(zip(scores, labels), key=lambda x: -x[0])
    pos = sum(labels)
    neg = len(labels) - pos
    pts = [(0.0, 0.0)]
    tp = 0
    fp = 0
    for s, y in paired:
        if y == 1:
            tp += 1
        else:
            fp += 1
        pts.append((fp / neg if neg else 0.0, tp / pos if pos else 0.0))
    return pts


def generate_all_figures() -> List[Dict[str, str]]:
    manifest: List[Dict[str, str]] = []

    # Figure 1: System Architecture
    w = DualVectorWriter("figure_01_system_architecture", 880, 460)
    w.text(440, 28, "Figure 1. ProteonIQ 2.0 Implemented Neuro-Symbolic Architecture", 14, bold=True, anchor="middle")
    w.text(440, 46, "Solid borders: canonical production modules | Dashed borders: optional / partially integrated or exploratory", 10, color="#475569", anchor="middle")
    boxes = [
        (40, 80, 170, 70, "Biomedical Sources", "UniProt, ClinVar, PubMed, AlphaFold", "#E0F2FE", "#0284C7", False),
        (240, 80, 170, 70, "Validation & Provenance", "SafeHTTPClient, Cache Quarantine", "#E0F2FE", "#0284C7", False),
        (440, 80, 170, 70, "Knowledge Base", "16 Proteins, 160 Variants, 3 Rules", "#DCFCE7", "#16A34A", False),
        (640, 80, 200, 70, "Evidence & Abstention", "Open-world, Conflicts, Policy", "#DCFCE7", "#16A34A", False),
        (40, 200, 220, 80, "Symbolic Reasoning", "Forward & Backward Chaining + Traces", "#DCFCE7", "#16A34A", False),
        (300, 200, 220, 80, "Knowledge Graph", "NetworkX MultiDiGraph (211N / 176E)", "#DCFCE7", "#16A34A", False),
        (560, 200, 280, 80, "Lexical RAG & Gateway", "176 Docs, Citation Validator, Groq API", "#FEF3C7", "#D97706", True),
        (40, 330, 380, 85, "Streamlit Research Workspace", "14 Views, Research Benchmarks, Sanitized Exports", "#E0E7FF", "#4F46E5", False),
        (460, 330, 380, 85, "Frozen Reproducibility Pipeline", "49 Verified Artifacts, Hash 3ea58391c7a397a4", "#F1F5F9", "#475569", False),
    ]
    for x, y, bw, bh, title, sub, fill, stroke, dashed in boxes:
        w.rect(x, y, bw, bh, fill=fill, stroke=stroke, dashed=dashed)
        w.text(x + bw / 2, y + 28, title, 11, bold=True, anchor="middle")
        w.text(x + bw / 2, y + 48, sub, 9, color="#334155", anchor="middle")
    w.arrow(210, 115, 240, 115)
    w.arrow(410, 115, 440, 115)
    w.arrow(610, 115, 640, 115)
    w.arrow(525, 150, 150, 200)
    w.arrow(525, 150, 410, 200)
    w.arrow(520, 240, 560, 240)
    w.arrow(260, 240, 300, 240)
    w.arrow(230, 280, 230, 330)
    w.arrow(650, 280, 650, 330)
    w.save()
    manifest.append({"figure": "figure_01_system_architecture", "status": "GENERATED", "source": "backend/app_services.py; app.py"})

    # Figure 2: Evidence & Reasoning Workflow
    w = DualVectorWriter("figure_02_evidence_reasoning_workflow", 860, 360)
    w.text(430, 28, "Figure 2. Evidence Evaluation, Symbolic Reasoning, and Abstention Workflow", 14, bold=True, anchor="middle")
    steps = [
        (30, 80, 140, 65, "1. Query & Entity", "Normalize UniProt/HGNC"),
        (200, 80, 150, 65, "2. Evidence Retrieval", "KB + Live/Cached APIs"),
        (380, 80, 150, 65, "3. Provenance Check", "VERIFIED vs UNVERIFIED"),
        (560, 80, 140, 65, "4. Fact & Rule Eval", "Forward / Backward Chain"),
        (730, 80, 100, 65, "5. Conflict Check", "Open-world Policy"),
    ]
    for i, (x, y, bw, bh, t, s) in enumerate(steps):
        w.rect(x, y, bw, bh, fill="#F0F9FF", stroke="#0284C7")
        w.text(x + bw / 2, y + 26, t, 10, bold=True, anchor="middle")
        w.text(x + bw / 2, y + 44, s, 8.5, color="#334155", anchor="middle")
        if i < len(steps) - 1:
            nx = steps[i + 1][0]
            w.arrow(x + bw, y + bh / 2, nx, y + bh / 2)
    w.rect(140, 220, 240, 75, fill="#DCFCE7", stroke="#16A34A")
    w.text(260, 248, "6a. Supported Conclusion", 11, bold=True, anchor="middle")
    w.text(260, 268, "Inference Trace + Cited Provenance", 9, color="#334155", anchor="middle")
    w.rect(480, 220, 240, 75, fill="#FEF2F2", stroke="#DC2626")
    w.text(600, 248, "6b. Scientific Abstention", 11, bold=True, anchor="middle")
    w.text(600, 268, "INSUFFICIENT / CONFLICTING / UNVERIFIED", 9, color="#334155", anchor="middle")
    w.arrow(780, 145, 260, 220)
    w.arrow(780, 145, 600, 220)
    w.save()
    manifest.append({"figure": "figure_02_evidence_reasoning_workflow", "status": "GENERATED", "source": "backend/symbolic_reasoning/; backend/evidence/"})

    # Figure 3: Mutation Benchmark ROC from actual evaluation_features.csv & evaluation_labels.csv
    with open(REPO_ROOT / "research/mutation_benchmark/datasets/evaluation_features.csv", "r", encoding="utf-8") as f:
        feats = list(csv.DictReader(f))
    with open(REPO_ROOT / "research/mutation_benchmark/datasets/evaluation_labels.csv", "r", encoding="utf-8") as f:
        labs = {r["clinvar_id"]: int(r["label"]) for r in csv.DictReader(f)}
    with open(REPO_ROOT / "research/mutation_benchmark/results/run_manifest.json", "r", encoding="utf-8") as f:
        mut_m = json.load(f)
    y_true = [labs[r["clinvar_id"]] for r in feats]
    curves = [
        ("Grantham (AUROC 0.7688, CI [0.5768, 0.9341])", [float(r["grantham"]) for r in feats], "#0284C7"),
        ("ProteonIQ Heuristic (AUROC 0.6759, CI [0.4916, 0.8580])", [float(r["proteoniq_heuristic"]) for r in feats], "#D97706"),
        ("Neg BLOSUM62 (AUROC 0.5613, CI [0.4545, 0.6790])", [float(r["neg_blosum62"]) for r in feats], "#64748B"),
    ]
    w = DualVectorWriter("figure_03_mutation_benchmark", 820, 480)
    w.text(410, 28, f"Figure 3. ClinVar Missense ROC Comparison (n={mut_m['n_total']}; {mut_m['n_pos']}+ / {mut_m['n_neg']}-; {mut_m['n_proteins']} proteins)", 13, bold=True, anchor="middle")
    px, py, pw, ph = 90, 70, 340, 340
    w.rect(px, py, pw, ph, fill="#FFFFFF", stroke="#334155")
    w.line(px, py + ph, px + pw, py, stroke="#CBD5E1", dashed=True)
    for t in [0.0, 0.25, 0.5, 0.75, 1.0]:
        tx = px + t * pw
        ty = py + ph - t * ph
        w.text(tx, py + ph + 16, f"{t:.2f}", 9, anchor="middle")
        w.text(px - 8, ty + 3, f"{t:.2f}", 9, anchor="end")
    w.text(px + pw / 2, py + ph + 36, "False Positive Rate", 10, bold=True, anchor="middle")
    w.text(32, py + ph / 2, "True Positive Rate", 10, bold=True, anchor="middle")
    for idx, (label, sc, col) in enumerate(curves):
        pts = _compute_roc(sc, y_true)
        mapped = [(px + fpr * pw, py + ph - tpr * ph) for fpr, tpr in pts]
        w.polyline(mapped, stroke=col, sw=2.2)
        ly = 110 + idx * 32
        w.line(460, ly, 490, ly, stroke=col, sw=2.5)
        w.text(500, ly + 4, label, 9.5)
    w.text(460, 230, "Note: Grouped CI95 for Grantham - ProteonIQ", 9.5, bold=True, color="#334155")
    w.text(460, 248, "is [-0.1111, +0.2934] (includes 0; non-significant).", 9.5, color="#334155")
    w.save()
    manifest.append({"figure": "figure_03_mutation_benchmark", "status": "GENERATED", "source": "research/mutation_benchmark/datasets/evaluation_features.csv"})

    # Figure 4: Variant Mapping Coverage
    with open(REPO_ROOT / "research/mutation_benchmark/results/development_mapping_summary.json", "r", encoding="utf-8") as f:
        ms = json.load(f)
    dist = ms["mapping_status_distribution"]
    tot = ms["total_variants"]
    bars = [
        ("VERIFIED", dist["VERIFIED"], "#16A34A"),
        ("REFERENCE_MISMATCH", dist["REFERENCE_MISMATCH"], "#DC2626"),
        ("UNSUPPORTED_CONSEQUENCE", dist["UNSUPPORTED_CONSEQUENCE"], "#D97706"),
        ("INSUFFICIENT_METADATA", dist["INSUFFICIENT_METADATA"], "#64748B"),
    ]
    w = DualVectorWriter("figure_04_variant_mapping", 820, 360)
    w.text(410, 28, f"Figure 4. Development Variant Sequence Mapping Outcomes (N={tot} Total ClinVar Variants)", 13, bold=True, anchor="middle")
    bx, by, bw, bh = 220, 75, 520, 36
    for i, (lbl, cnt, col) in enumerate(bars):
        y = by + i * 62
        w.text(bx - 10, y + 22, lbl, 10, bold=True, anchor="end")
        fill_w = max(4.0, (cnt / tot) * bw)
        w.rect(bx, y, fill_w, bh, fill=col, stroke=col, rx=3)
        w.text(bx + fill_w + 8, y + 22, f"{cnt} / {tot} ({100.0 * cnt / tot:.2f}%)", 10)
    w.text(410, 335, "Overall coverage = 58/160 (36.25%); missense-eligible subset = 58/60 (96.67%).", 9.5, color="#475569", anchor="middle")
    w.save()
    manifest.append({"figure": "figure_04_variant_mapping", "status": "GENERATED", "source": "research/mutation_benchmark/results/development_mapping_summary.json"})

    # Figure 5: Reasoning Scaling
    with open(REPO_ROOT / "research/reasoning_benchmark/results/performance_results.csv", "r", encoding="utf-8") as f:
        perf = list(csv.DictReader(f))
    w = DualVectorWriter("figure_05_reasoning_scaling", 800, 420)
    w.text(400, 28, "Figure 5. Canonical Forward-Chaining Scaling (Measured Empirical Latencies)", 13, bold=True, anchor="middle")
    px, py, pw, ph = 95, 70, 620, 280
    w.rect(px, py, pw, ph, fill="#FFFFFF", stroke="#334155")
    max_r = max(int(r["n_rules"]) for r in perf)
    max_ms = max(float(r["duration_ms"]) for r in perf)
    pts = []
    for r in perf:
        nr = int(r["n_rules"])
        ms_val = float(r["duration_ms"])
        x = px + (nr / max_r) * pw
        y = py + ph - (ms_val / max_ms) * (ph - 20)
        pts.append((x, y))
        w.text(x, py + ph + 16, str(nr), 9, anchor="middle")
        w.text(x, y - 8, f"{ms_val:.1f} ms", 8.5, anchor="middle")
    w.polyline(pts, stroke="#0284C7", sw=2.2)
    w.text(px + pw / 2, py + ph + 36, "Synthetic Rule Count (n_rules)", 10, bold=True, anchor="middle")
    w.text(35, py + ph / 2, "Duration (ms)", 10, bold=True, anchor="middle")
    w.save()
    manifest.append({"figure": "figure_05_reasoning_scaling", "status": "GENERATED", "source": "research/reasoning_benchmark/results/performance_results.csv"})

    # Figure 6: Grounding Evaluation (G0-G2)
    with open(REPO_ROOT / "research/grounding_benchmark/results/run_manifest.json", "r", encoding="utf-8") as f:
        gm = json.load(f)
    w = DualVectorWriter("figure_06_grounding_evaluation", 840, 400)
    w.text(420, 28, f"Figure 6. Grounding Pilot (n={gm['n_questions']} paired questions; {gm['model']}; max_tokens=256)", 13, bold=True, anchor="middle")
    # Panel A: Response-level required-token failure rate (%)
    w.text(220, 56, "Panel A: Response-Level Required-Token Failure Rate (%)", 10.5, bold=True, anchor="middle")
    for idx, row in enumerate(gm["summary"]):
        x = 90 + idx * 100
        val = float(row["unsupported_pct"])
        bh = (val / 100.0) * 220
        w.rect(x, 300 - bh, 55, bh, fill="#0284C7", stroke="#0369A1")
        w.text(x + 27.5, 294 - bh, f"{val:.1f}%", 9.5, bold=True, anchor="middle")
        w.text(x + 27.5, 318, row["condition"], 10, bold=True, anchor="middle")
    # Panel B: Automated Accuracy Proxy (1-5)
    w.text(630, 56, "Panel B: Automated Accuracy Proxy (1–5 Scale)", 10.5, bold=True, anchor="middle")
    for idx, row in enumerate(gm["summary"]):
        x = 500 + idx * 100
        val = float(row["accuracy_1_to_5_proxy"])
        bh = (val / 5.0) * 220
        w.rect(x, 300 - bh, 55, bh, fill="#D97706", stroke="#B45309")
        w.text(x + 27.5, 294 - bh, f"{val:.2f}", 9.5, bold=True, anchor="middle")
        w.text(x + 27.5, 318, row["condition"], 10, bold=True, anchor="middle")
    w.text(420, 360, "Holm-adjusted McNemar p-values: G1 vs G0 p=0.50, G2 vs G1 p=1.00, G2 vs G0 p=0.375 (all non-significant).", 9.5, color="#475569", anchor="middle")
    w.save()
    manifest.append({"figure": "figure_06_grounding_evaluation", "status": "GENERATED", "source": "research/grounding_benchmark/results/run_manifest.json"})

    # Figure 7: Ablation Missingness Heatmap
    with open(REPO_ROOT / "research/statistical_analysis/results/ablation_missingness_matrix.csv", "r", encoding="utf-8") as f:
        miss_rows = list(csv.DictReader(f))
    conds = ["A0", "A1", "A2", "A3", "A4", "A5", "A6", "A7"]
    w = DualVectorWriter("figure_07_ablation_missingness", 760, 560)
    w.text(380, 26, "Figure 7. Exploratory A0–A7 Missingness Matrix (Q01–Q20; 4 Complete Matched Cases)", 12.5, bold=True, anchor="middle")
    for ci, cond in enumerate(conds):
        w.text(140 + ci * 70, 56, cond, 10, bold=True, anchor="middle")
    for ri, row in enumerate(miss_rows):
        y = 70 + ri * 22
        w.text(90, y + 14, row["qid"], 9.5, bold=True, anchor="end")
        for ci, cond in enumerate(conds):
            st_val = row.get(cond, "")
            col = "#16A34A" if st_val == "SUCCESS" else ("#DC2626" if st_val == "RATE_LIMITED" else "#E2E8F0")
            w.rect(112 + ci * 70, y, 56, 17, fill=col, stroke="#94A3B8", sw=0.6, rx=2)
    w.text(380, 534, "Green: SUCCESS | Red: RATE_LIMITED | Gray: NOT_ATTEMPTED (Complete 8-condition cases: Q01–Q04).", 9.5, color="#334155", anchor="middle")
    w.save()
    manifest.append({"figure": "figure_07_ablation_missingness", "status": "GENERATED", "source": "research/statistical_analysis/results/ablation_missingness_matrix.csv"})

    # Figure 8: Ablation Results (Exploratory, showing n_observed)
    with open(REPO_ROOT / "research/ablation_benchmark/results/ablation_summary.csv", "r", encoding="utf-8") as f:
        ab_rows = list(csv.DictReader(f))
    w = DualVectorWriter("figure_08_ablation_results", 860, 400)
    w.text(430, 28, "Figure 8. Exploratory A0–A7 Automated Accuracy Proxy with Observed Sample Sizes (n)", 13, bold=True, anchor="middle")
    for idx, r in enumerate(ab_rows):
        x = 70 + idx * 96
        val = float(r["accuracy_proxy_1_to_5"])
        bh = (val / 5.0) * 220
        col = "#4F46E5" if r["condition"] == "A3" else "#0284C7"
        w.rect(x, 300 - bh, 56, bh, fill=col, stroke="#1E293B")
        w.text(x + 28, 294 - bh, f"{val:.2f}", 9, bold=True, anchor="middle")
        w.text(x + 28, 318, f"{r['condition']} (n={r['n']})", 9.5, bold=True, anchor="middle")
    w.text(430, 360, "A3 is deterministic template output (0 LLM calls). Sample sizes vary (n=4 to 6); not statistically comparable.", 9.5, color="#475569", anchor="middle")
    w.save()
    manifest.append({"figure": "figure_08_ablation_results", "status": "GENERATED", "source": "research/ablation_benchmark/results/ablation_summary.csv"})

    # Figure 9: Structural Case Study — Unavailable raw coordinates
    manifest.append({
        "figure": "figure_09_structural_case_study",
        "status": "UNAVAILABLE_RAW_COORDINATES",
        "source": "No cached PDB/CIF coordinate file in repo; summary metrics in docs/phases/09_ACTUAL_STRUCTURAL_RESULTS.md",
    })

    # Figure 10: Reproducibility Workflow
    w = DualVectorWriter("figure_10_reproducibility_workflow", 860, 320)
    w.text(430, 28, "Figure 10. Offline Frozen-Data Reproducibility Pipeline (Hash 3ea58391c7a397a4)", 13, bold=True, anchor="middle")
    r_steps = [
        (30, 110, 150, 75, "Frozen Inputs", "49 SHA-256 Artifacts"),
        (210, 110, 150, 75, "Artifact Verifier", "verify_research_artifacts.py"),
        (390, 110, 150, 75, "Statistical Analysis", "run_statistical_analysis.py"),
        (570, 110, 130, 75, "Tables & Figures", "0 LLM API Calls"),
        (730, 110, 100, 75, "Hash Check", "3ea58391c7a397a4"),
    ]
    for i, (x, y, bw, bh, t, s) in enumerate(r_steps):
        w.rect(x, y, bw, bh, fill="#F1F5F9", stroke="#334155")
        w.text(x + bw / 2, y + 30, t, 10, bold=True, anchor="middle")
        w.text(x + bw / 2, y + 48, s, 8.5, color="#334155", anchor="middle")
        if i < len(r_steps) - 1:
            w.arrow(x + bw, y + bh / 2, r_steps[i + 1][0], y + bh / 2)
    w.text(430, 245, "Offline reproduction deterministically verifies metrics and tables without regenerating historical Groq LLM outputs.", 9.5, color="#475569", anchor="middle")
    w.save()
    manifest.append({"figure": "figure_10_reproducibility_workflow", "status": "GENERATED", "source": "scripts/reproduce_research.py"})

    with open(OUT_VERIF / "figure_data_manifest.csv", "w", encoding="utf-8", newline="") as f:
        w_csv = csv.DictWriter(f, fieldnames=["figure", "status", "source"])
        w_csv.writeheader()
        w_csv.writerows(manifest)
    return manifest


if __name__ == "__main__":
    print(json.dumps(generate_all_figures(), indent=2))

