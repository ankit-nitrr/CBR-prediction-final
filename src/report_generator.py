"""
GeoCBR Intelligence - ReportLab PDF Prediction Report Generator.
Generates an engineering-grade PDF summary of CBR prediction, conformal uncertainty,
Soil Reliability Index (SRI), individual model outputs, and test recommendations.
"""

import io
from datetime import datetime
from typing import Dict, Any, Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable


NAVY = colors.HexColor("#0F172A")
TEAL = colors.HexColor("#0D9488")
BLUE = colors.HexColor("#2563EB")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")
BG_LIGHT = colors.HexColor("#F8FAFC")
BORDER = colors.HexColor("#CBD5E1")


def generate_prediction_pdf(
    soil_input: Dict[str, Any],
    prediction: Dict[str, Any],
    recommendation: Optional[Dict[str, Any]] = None,
) -> bytes:
    """Builds a downloadable PDF report and returns raw bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=16 * mm,
        title="GeoCBR Intelligence - Geotechnical CBR Prediction Report",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "GeoTitle",
        parent=styles["Heading1"],
        fontSize=16,
        textColor=NAVY,
        spaceAfter=2,
        fontName="Helvetica-Bold",
    )
    subtitle_style = ParagraphStyle(
        "GeoSubtitle",
        parent=styles["Normal"],
        fontSize=9,
        textColor=MUTED,
        spaceAfter=8,
    )
    h2_style = ParagraphStyle(
        "GeoH2",
        parent=styles["Heading2"],
        fontSize=11,
        textColor=NAVY,
        spaceBefore=10,
        spaceAfter=4,
        fontName="Helvetica-Bold",
    )
    body_style = ParagraphStyle(
        "GeoBody",
        parent=styles["Normal"],
        fontSize=9,
        textColor=SLATE,
        leading=13,
    )
    disclaimer_style = ParagraphStyle(
        "GeoDisclaimer",
        parent=styles["Normal"],
        fontSize=8,
        textColor=MUTED,
        leading=11,
    )

    story = []

    # Header
    story.append(Paragraph("GeoCBR Intelligence — Geotechnical CBR Prediction Report", title_style))
    story.append(
        Paragraph(
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | "
            "B.Tech Final Year Project — Aditya Kumar Soni (23114007), Civil Engineering, NIT Raipur",
            subtitle_style,
        )
    )
    story.append(HRFlowable(width="100%", thickness=1.2, color=TEAL, spaceAfter=8))

    # 1. Key Prediction Summary
    story.append(Paragraph("1. Prediction & Conformal Uncertainty Summary", h2_style))
    summary_data = [
        ["Metric", "Value", "Metric", "Value"],
        [
            "Predicted Soaked CBR",
            f"{prediction['predicted_cbr']:.2f} %",
            "Primary Model",
            prediction["primary_model"],
        ],
        [
            "90% Prediction Interval",
            f"[{prediction['lower_bound_90']:.2f}%, {prediction['upper_bound_90']:.2f}%]",
            "Interval Width (PIW)",
            f"{prediction['interval_width']:.2f} %",
        ],
        [
            "Soil Reliability Index (SRI)",
            f"{prediction['sri']:.1f} / 100",
            "Reliability Status",
            prediction["reliability_classification"],
        ],
        [
            "Model Disagreement (Std)",
            f"{prediction['model_disagreement_std']:.2f} %",
            "Domain Distance",
            f"{prediction['domain_distance']:.2f} ({prediction['domain_assessment'].split('(')[0].strip()})",
        ],
    ]
    t_summary = Table(summary_data, colWidths=[42 * mm, 45 * mm, 38 * mm, 49 * mm])
    t_summary.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("BACKGROUND", (0, 1), (0, -1), BG_LIGHT),
                ("BACKGROUND", (2, 1), (2, -1), BG_LIGHT),
                ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 1), (2, -1), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    story.append(t_summary)

    # 2. Soil Metadata & Input Parameters
    story.append(Paragraph("2. Soil Metadata & Laboratory Input Parameters", h2_style))
    def _fmt(val, unit=""):
        if val is None:
            return "Unavailable (Imputed)"
        return f"{val}{unit}"

    input_data = [
        ["Parameter", "Value", "Parameter", "Value"],
        ["Region", str(soil_input.get("region", "-")), "State", str(soil_input.get("state", "-"))],
        ["Geological Soil Type", str(soil_input.get("soil_type", "-")), "USCS Classification", str(soil_input.get("soil_classification", "-"))],
        ["Compaction Method", str(soil_input.get("compaction_method", "-")), "Plasticity Status", "Non-Plastic (NP)" if soil_input.get("is_non_plastic") else "Plastic"],
        ["Gravel (> 4.75 mm)", _fmt(soil_input.get("gravel_pct"), " %"), "Liquid Limit (LL)", _fmt(soil_input.get("LL"), " %")],
        ["Sand (0.075 - 4.75 mm)", _fmt(soil_input.get("sand_pct"), " %"), "Plastic Limit (PL)", _fmt(soil_input.get("PL"), " %")],
        ["Fines (< 75 µm)", _fmt(soil_input.get("fines_pct"), " %"), "Plasticity Index (PI)", _fmt(soil_input.get("PI"), " %")],
        ["Max Dry Density (MDD)", _fmt(soil_input.get("MDD"), " g/cm³"), "Optimum Moisture (OMC)", _fmt(soil_input.get("OMC"), " %")],
    ]
    t_input = Table(input_data, colWidths=[42 * mm, 45 * mm, 42 * mm, 45 * mm])
    t_input.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), TEAL),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("BACKGROUND", (0, 1), (0, -1), BG_LIGHT),
                ("BACKGROUND", (2, 1), (2, -1), BG_LIGHT),
                ("PADDING", (0, 0), (-1, -1), 4.5),
            ]
        )
    )
    story.append(t_input)

    if prediction.get("missing_features"):
        story.append(Spacer(1, 4))
        story.append(
            Paragraph(
                f"<b>Imputed Parameters:</b> {', '.join(prediction['missing_features'])} were marked unavailable and imputed using training-set medians rather than zero-filled.",
                body_style,
            )
        )

    # 3. Individual Model Predictions & SRI Breakdown
    story.append(Paragraph("3. Multi-Model Ensemble Predictions & SRI Breakdown", h2_style))
    model_rows = [["Algorithm", "Predicted CBR (%)", "Ensemble Role"]]
    for m in prediction["individual_models"]:
        model_rows.append([m["Model"], f"{m['Predicted CBR (%)']:.2f} %", m["Role"]])
    t_models = Table(model_rows, colWidths=[78 * mm, 45 * mm, 51 * mm])
    t_models.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("PADDING", (0, 0), (-1, -1), 4.5),
            ]
        )
    )
    story.append(t_models)

    sb = prediction["sri_breakdown"]
    story.append(Spacer(1, 5))
    story.append(
        Paragraph(
            f"<b>SRI Component Scores:</b> Model Agreement = {sb['agreement_score']}/100 (weight 0.35) | "
            f"Interval Sharpness = {sb['interval_sharpness_score']}/100 (weight 0.40) | "
            f"Domain Proximity = {sb['domain_proximity_score']}/100 (weight 0.25).",
            body_style,
        )
    )

    # 4. Minimum-Test Verification Recommendation
    if recommendation:
        story.append(Paragraph("4. Minimum-Test Verification Recommendation", h2_style))
        story.append(Paragraph(f"<b>Decision:</b> {recommendation.get('decision', '-')} — {recommendation.get('message', '')}", body_style))
        rankings = recommendation.get("candidate_rankings") or []
        if rankings:
            rec_rows = [["Rank", "Candidate Test", "Exp. ΔU", "Time (hr)", "Cost", "Effort", "TSS"]]
            for idx, r in enumerate(rankings, start=1):
                rec_rows.append([
                    f"#{idx}",
                    r["test_name"],
                    f"{r['expected_delta_u']:.3f}",
                    f"{r['time_hr']:.1f}",
                    f"{r['cost_rating']:.1f}",
                    f"{r['effort_rating']:.1f}",
                    f"{r['tss']:.3f}",
                ])
            t_rec = Table(rec_rows, colWidths=[14 * mm, 68 * mm, 18 * mm, 18 * mm, 16 * mm, 18 * mm, 22 * mm])
            t_rec.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                        ("FONTSIZE", (0, 0), (-1, -1), 8),
                        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                        ("PADDING", (0, 0), (-1, -1), 4),
                    ]
                )
            )
            story.append(Spacer(1, 4))
            story.append(t_rec)

    # Disclaimer
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.6, color=BORDER, spaceAfter=5))
    story.append(
        Paragraph(
            "<b>Engineering Disclaimer:</b> GeoCBR Intelligence is a geotechnical research and decision-support "
            "framework. Nominal conformal coverage (90%) depends on statistical exchangeability assumptions and does "
            "not guarantee coverage for every individual soil specimen or unrepresented region. Soil Reliability Index (SRI) "
            "is a composite heuristic indicator, not a calibrated probability of safety. Machine learning predictions support "
            "preliminary design and test prioritization, and do not replace mandatory IS 2720 Part 16 / ASTM D1883-16 "
            "laboratory CBR verification for critical highway and pavement infrastructure.",
            disclaimer_style,
        )
    )

    doc.build(story)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
