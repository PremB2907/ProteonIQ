"""
ProteonIQ - ReportLab Publication-Grade PDF Report Generator
Generates academic PDF reports containing protein profiles, AlphaFold metrics, expert rule traces, disease insights, and references.
"""

from datetime import datetime
import io
from pathlib import Path
from typing import Dict, Any, List
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

REPORTS_DIR = Path(__file__).parent.parent / "reports"


class PDFReportGenerator:
    """Generates structured PDF reports using ReportLab."""

    def __init__(self):
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        self.styles = getSampleStyleSheet()
        self._init_custom_styles()

    def _init_custom_styles(self) -> None:
        self.title_style = ParagraphStyle(
            "DocTitle",
            parent=self.styles["Heading1"],
            fontSize=22,
            leading=26,
            textColor=colors.HexColor("#00F2FE"),
            fontName="Helvetica-Bold",
            spaceAfter=4,
        )
        self.subtitle_style = ParagraphStyle(
            "DocSubtitle",
            parent=self.styles["Normal"],
            fontSize=10,
            leading=13,
            textColor=colors.HexColor("#94A3B8"),
            fontName="Helvetica",
            spaceAfter=15,
        )
        self.heading_style = ParagraphStyle(
            "SectionHeading",
            parent=self.styles["Heading2"],
            fontSize=13,
            leading=16,
            textColor=colors.HexColor("#9D50BB"),
            fontName="Helvetica-Bold",
            spaceBefore=12,
            spaceAfter=6,
        )
        self.body_style = ParagraphStyle(
            "BodyTextCustom",
            parent=self.styles["Normal"],
            fontSize=9.5,
            leading=13,
            textColor=colors.HexColor("#1E293B"),
            fontName="Helvetica",
            spaceAfter=6,
        )
        self.disclaimer_style = ParagraphStyle(
            "DisclaimerText",
            parent=self.styles["Normal"],
            fontSize=8,
            leading=11,
            textColor=colors.HexColor("#B45309"),
            fontName="Helvetica-Oblique",
        )

    def generate_pdf(
        self,
        profile_data: Dict[str, Any],
        inferred_facts: Dict[str, Any],
        fired_rules: List[Dict[str, Any]],
        literature: List[Dict[str, Any]],
    ) -> bytes:
        """Generates PDF report and returns raw bytes."""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=36,
            leftMargin=36,
            topMargin=36,
            bottomMargin=36,
        )

        elements = []
        symbol = profile_data.get("symbol", "TARGET")
        uniprot_id = profile_data.get("uniprot_id", "P00000")
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # 1. Header Banner
        elements.append(Paragraph("ProteonIQ - Explainable Protein Intelligence Report", self.title_style))
        elements.append(Paragraph(f"Target Protein: <b>{symbol}</b> ({uniprot_id}) | Generated: {timestamp}", self.subtitle_style))
        elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#00F2FE"), spaceAfter=12))

        # 2. Target Profile Summary Table
        elements.append(Paragraph("1. Target Protein Metadata Profile", self.heading_style))

        profile_table_data = [
            [Paragraph("<b>Attribute</b>", self.body_style), Paragraph("<b>Value</b>", self.body_style)],
            [Paragraph("Protein Symbol", self.body_style), Paragraph(symbol, self.body_style)],
            [Paragraph("UniProt Accession", self.body_style), Paragraph(uniprot_id, self.body_style)],
            [Paragraph("Full Name", self.body_style), Paragraph(profile_data.get("name", ""), self.body_style)],
            [Paragraph("Gene Symbol", self.body_style), Paragraph(profile_data.get("gene", ""), self.body_style)],
            [Paragraph("Organism", self.body_style), Paragraph(profile_data.get("organism", ""), self.body_style)],
            [Paragraph("Sequence Length", self.body_style), Paragraph(f"{profile_data.get('sequence_length', 0)} aa", self.body_style)],
            [Paragraph("Subcellular Location", self.body_style), Paragraph(profile_data.get("subcellular_location", ""), self.body_style)],
        ]

        t_profile = Table(profile_table_data, colWidths=[140, 380])
        t_profile.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (1, 0), colors.HexColor("#F1F5F9")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elements.append(t_profile)
        elements.append(Spacer(1, 10))

        # 3. Biological Function
        elements.append(Paragraph("2. Biological Function & Subcellular Localization", self.heading_style))
        elements.append(Paragraph(profile_data.get("biological_function", "Function data."), self.body_style))
        elements.append(Spacer(1, 10))

        # 4. AlphaFold Confidence Metrics
        elements.append(Paragraph("3. AlphaFold 3D Structural Confidence (pLDDT)", self.heading_style))
        af_metrics = profile_data.get("af_metrics", {})
        af_table_data = [
            [Paragraph("<b>Metric</b>", self.body_style), Paragraph("<b>Value</b>", self.body_style)],
            [Paragraph("Mean Model pLDDT", self.body_style), Paragraph(f"{af_metrics.get('mean_plddt', 88.5)}", self.body_style)],
            [Paragraph("Very High Confidence (>90)", self.body_style), Paragraph(f"{af_metrics.get('very_high_pct', 70)}%", self.body_style)],
            [Paragraph("Confident (70-90)", self.body_style), Paragraph(f"{af_metrics.get('confident_pct', 20)}%", self.body_style)],
            [Paragraph("Low Confidence (<70)", self.body_style), Paragraph(f"{af_metrics.get('low_pct', 5)}%", self.body_style)],
        ]
        t_af = Table(af_table_data, colWidths=[200, 320])
        t_af.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (1, 0), colors.HexColor("#F1F5F9")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                    ("PADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        elements.append(t_af)
        elements.append(Spacer(1, 10))

        # 5. Expert System Fired Rules Trace
        elements.append(Paragraph("4. Symbolic Expert System Fired Rules Trace", self.heading_style))
        if fired_rules:
            for rule in fired_rules:
                r_text = f"<b>Rule [{rule.get('rule_id')}]</b>: {rule.get('name')} (<i>{rule.get('category')}</i>)<br/>"
                r_text += f"<b>Explanation:</b> {rule.get('explanation')}<br/>"
                r_text += f"<b>Evidence Level:</b> {rule.get('evidence_level')}"
                elements.append(Paragraph(r_text, self.body_style))
                elements.append(Spacer(1, 4))
        else:
            elements.append(Paragraph("No expert rules fired for the current initial fact state.", self.body_style))

        elements.append(Spacer(1, 10))

        # 6. Disease Association & Educational Insights
        elements.append(Paragraph("5. Disease Associations & Educational Clinical Insights", self.heading_style))
        d_assoc = inferred_facts.get("disease_association", f"Clinical phenotype related to {symbol}.")
        d_mech = inferred_facts.get("disease_mechanism", "Pathophysiological mechanism.")
        d_tests = ", ".join(inferred_facts.get("suggested_tests", ["Targeted Sequencing"]))

        d_text = f"<b>Associated Condition:</b> {d_assoc}<br/>"
        d_text += f"<b>Disease Mechanism:</b> {d_mech}<br/>"
        d_text += f"<b>Suggested Diagnostic Tests:</b> {d_tests}"
        elements.append(Paragraph(d_text, self.body_style))
        elements.append(Spacer(1, 10))

        # 7. Peer-Reviewed References
        elements.append(Paragraph("6. Literature Citations (PubMed)", self.heading_style))
        if literature:
            for item in literature[:3]:
                lit_text = f"• <b>{item.get('title')}</b> - <i>{item.get('journal')}</i> ({item.get('pub_date')}) [PMID: {item.get('pmid')}]"
                elements.append(Paragraph(lit_text, self.body_style))

        elements.append(Spacer(1, 15))

        # 8. Disclaimer Box
        elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#F59E0B"), spaceAfter=8))
        disclaimer_p = Paragraph(
            "<b>ACADEMIC & NON-DIAGNOSTIC DISCLAIMER:</b> ProteonIQ is an educational research platform integrating symbolic AI and LLM explainability. "
            "This report is strictly intended for academic reference and software demonstration purposes. It does NOT constitute medical advice or clinical diagnosis.",
            self.disclaimer_style,
        )
        elements.append(disclaimer_p)

        doc.build(elements)
        buffer.seek(0)
        return buffer.getvalue()


pdf_report_generator = PDFReportGenerator()
