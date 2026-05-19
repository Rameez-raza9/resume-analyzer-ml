"""
app/services/report_service.py — Generate downloadable PDF analysis report.
"""

from io import BytesIO
from typing import Any, Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.utils.logger import get_logger

logger = get_logger(__name__)


def build_pdf_report(analysis: Dict[str, Any], filename: str = "resume") -> bytes:
    """
    Create a PDF report from analysis results.

    Args:
        analysis: Output from AnalysisService.analyze() or API JSON
        filename: Original resume filename (for header only)

    Returns:
        PDF file as bytes
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=inch,
        leftMargin=inch,
        topMargin=inch,
        bottomMargin=inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "Title",
        parent=styles["Heading1"],
        fontSize=18,
        spaceAfter=12,
        textColor=colors.HexColor("#4f46e5"),
    )
    heading = styles["Heading2"]
    body = styles["BodyText"]

    story = []

    story.append(Paragraph("AI Resume Analyzer — Report", title_style))
    story.append(Paragraph(f"<b>File:</b> {filename}", body))
    story.append(Spacer(1, 0.2 * inch))

    story.append(Paragraph("Summary", heading))
    story.append(
        Paragraph(
            f"<b>Predicted Category:</b> {analysis.get('category', 'N/A')}<br/>"
            f"<b>ML Confidence:</b> {analysis.get('confidence', 0)}%<br/>"
            f"<b>Resume Score:</b> {analysis.get('resume_score', 0)}/100 "
            f"(Grade {analysis.get('resume_grade', '-')})",
            body,
        )
    )
    story.append(Spacer(1, 0.15 * inch))

    breakdown = analysis.get("score_breakdown") or {}
    if breakdown:
        story.append(Paragraph("Score Breakdown", heading))
        bd_data = [
            ["Metric", "Score"],
            ["ML Match", str(breakdown.get("ml_match", "-"))],
            ["Skill Coverage", str(breakdown.get("skill_coverage", "-"))],
            ["Length", str(breakdown.get("length", "-"))],
            ["Sections", str(breakdown.get("sections", "-"))],
            ["Word Count", str(breakdown.get("word_count", "-"))],
        ]
        t = Table(bd_data, colWidths=[2.5 * inch, 2 * inch])
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e0e7ff")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ]
            )
        )
        story.append(t)
        story.append(Spacer(1, 0.2 * inch))

    skills: List[str] = analysis.get("skills_found") or []
    story.append(Paragraph("Skills Found", heading))
    story.append(Paragraph(", ".join(skills) if skills else "None detected", body))
    story.append(Spacer(1, 0.15 * inch))

    missing: List[str] = analysis.get("missing_skills") or []
    story.append(Paragraph("Suggested Skills to Add", heading))
    story.append(
        Paragraph(", ".join(missing) if missing else "Great coverage!", body)
    )
    story.append(Spacer(1, 0.15 * inch))

    jobs = analysis.get("job_recommendations") or []
    if jobs:
        story.append(Paragraph("Job Recommendations", heading))
        job_rows = [["Job Title", "Category", "Match %"]]
        for job in jobs:
            job_rows.append(
                [
                    job.get("title", ""),
                    job.get("category", ""),
                    str(job.get("match_percent", "")),
                ]
            )
        jt = Table(job_rows, colWidths=[2.2 * inch, 1.8 * inch, 1 * inch])
        jt.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e0e7ff")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ]
            )
        )
        story.append(jt)
        story.append(Spacer(1, 0.2 * inch))

    all_scores = analysis.get("all_scores") or {}
    if all_scores:
        story.append(Paragraph("Category Scores", heading))
        score_rows = [["Category", "Confidence %"]]
        for cat, pct in all_scores.items():
            score_rows.append([cat, str(pct)])
        st = Table(score_rows, colWidths=[3 * inch, 1.5 * inch])
        st.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e0e7ff")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ]
            )
        )
        story.append(st)

    story.append(Spacer(1, 0.3 * inch))
    story.append(
        Paragraph(
            "<i>Generated by AI Resume Analyzer — TF-IDF + Logistic Regression</i>",
            styles["Italic"],
        )
    )

    doc.build(story)
    buffer.seek(0)
    logger.info("PDF report generated for %s", filename)
    return buffer.getvalue()
