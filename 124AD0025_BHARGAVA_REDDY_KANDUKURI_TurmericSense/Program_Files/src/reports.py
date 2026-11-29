"""
TurmericSense - Reporting & Export Subsystem
Industry 4.0 Data Analytics, Agronomic Auditing, and Formal Submission Reporting
"""

import os
import io
import pandas as pd
from datetime import datetime

# ReportLab imports for generating professional PDFs
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
    KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_csv_report(observations):
    """Converts observation records into a structured CSV string."""
    if not observations:
        return "No observation records available."
        
    df = pd.DataFrame(observations)
    columns_map = {
        "id": "ID",
        "timestamp": "Timestamp",
        "zone": "Field Zone",
        "prediction": "Diagnosis",
        "confidence": "Confidence Score",
        "status": "Crop Condition",
        "severity": "Severity Level",
        "advisory": "Agronomic Advisory",
        "notes": "Field Notes",
        "sensor_temperature": "Temp (°C)",
        "sensor_humidity": "Humidity (%)",
        "sensor_soil_moisture": "Soil Moisture (%)"
    }
    cols_to_use = [c for c in columns_map.keys() if c in df.columns]
    df_export = df[cols_to_use].rename(columns=columns_map)
    
    if "Confidence Score" in df_export.columns:
        df_export["Confidence Score"] = df_export["Confidence Score"].apply(lambda v: f"{v*100:.2f}%" if pd.notnull(v) else "")
        
    return df_export.to_csv(index=False)

def generate_telemetry_csv(sensor_logs):
    """Exports IoT telemetry history as CSV."""
    if not sensor_logs:
        return "No sensor telemetry records available."
    df = pd.DataFrame(sensor_logs)
    return df.to_csv(index=False)

def generate_irrigation_csv(irrigation_actions):
    """Exports irrigation actuation history as CSV."""
    if not irrigation_actions:
        return "No irrigation action records available."
    df = pd.DataFrame(irrigation_actions)
    return df.to_csv(index=False)

def generate_pdf_report(observations, active_zone="All Zones", field_notes="", sensor_logs=None, irrigation_actions=None, approvals=None):
    """
    Generates a formal multi-section Industry 4.0 Agronomic & Crop Health Audit PDF
    using ReportLab. Returns PDF file bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    
    styles = getSampleStyleSheet()
    primary_color = colors.HexColor("#1b5e20")  # Forest Green
    secondary_color = colors.HexColor("#2e7d32")
    accent_color = colors.HexColor("#e8f5e9")
    text_dark = colors.HexColor("#212121")
    
    # Custom styles
    title_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=primary_color,
        spaceAfter=3
    )
    subtitle_style = ParagraphStyle(
        "DocSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#616161"),
        spaceAfter=10
    )
    section_heading = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=secondary_color,
        spaceBefore=8,
        spaceAfter=4
    )
    cell_text = ParagraphStyle(
        "CellText",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.5,
        leading=9.5,
        textColor=text_dark
    )
    cell_header = ParagraphStyle(
        "CellHeader",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.5,
        leading=9.5,
        textColor=colors.white
    )
    disclaimer_text = ParagraphStyle(
        "Disclaimer",
        parent=styles["Italic"],
        fontName="Helvetica-Oblique",
        fontSize=6.5,
        leading=8.5,
        textColor=colors.HexColor("#757575")
    )
    
    elements = []
    
    # 1. Header & Title
    elements.append(Paragraph("TurmericSense: Industry 4.0 Smart Agriculture Audit Report", title_style))
    elements.append(Paragraph(
        f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | Target Scope: <b>{active_zone}</b> | AI Architecture: MobileNetV2 (97.50% Test Acc)",
        subtitle_style
    ))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=primary_color, spaceAfter=8))
    
    # 2. Executive Summary Metrics
    total_obs = len(observations)
    healthy_count = sum(1 for o in observations if "healthy" in str(o.get("prediction", "")).lower())
    diseased_count = total_obs - healthy_count
    healthy_pct = (healthy_count / total_obs * 100) if total_obs > 0 else 0
    
    summary_data = [
        [
            Paragraph("<b>Total Field Observations</b>", cell_text),
            Paragraph(f"<b>{total_obs}</b>", cell_text),
            Paragraph("<b>Optimal Canopy Proportion</b>", cell_text),
            Paragraph(f"<b>{healthy_count} ({healthy_pct:.1f}%)</b>", cell_text)
        ],
        [
            Paragraph("<b>Foliar/Root Pathogen Detections</b>", cell_text),
            Paragraph(f"<b>{diseased_count} ({100-healthy_pct:.1f}%)</b>", cell_text),
            Paragraph("<b>Edge Inference Model Size</b>", cell_text),
            Paragraph("<b>2.72 MB (TFLite MobileNetV2)</b>", cell_text)
        ],
        [
            Paragraph("<b>Industry 4.0 Subsystems</b>", cell_text),
            Paragraph("IoT, CPS, Digital Twin, HITL, Automation", cell_text),
            Paragraph("<b>Actuator Status & Governance</b>", cell_text),
            Paragraph("Closed-Loop Feedback + Dual Thresholds", cell_text)
        ]
    ]
    
    summary_table = Table(summary_data, colWidths=[130, 140, 130, 140])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), accent_color),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#a5d6a7")),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#c8e6c9")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 8))
    
    # 3. Observations Records Table
    elements.append(Paragraph("Crop Disease Diagnostic Log (MobileNetV2 Vision)", section_heading))
    
    table_headers = [
        Paragraph("Timestamp", cell_header),
        Paragraph("Zone", cell_header),
        Paragraph("Diagnosis", cell_header),
        Paragraph("Confidence", cell_header),
        Paragraph("Severity", cell_header),
        Paragraph("Agronomic Action & Field Notes", cell_header)
    ]
    
    table_rows = [table_headers]
    for obs in observations[:15]:
        conf_str = f"{obs.get('confidence', 0)*100:.1f}%"
        notes_full = obs.get("notes") or obs.get("advisory", "")
        if len(notes_full) > 85:
            notes_full = notes_full[:85] + "..."
            
        row = [
            Paragraph(obs.get("timestamp", "")[:16], cell_text),
            Paragraph(obs.get("zone", "").split(" ")[0], cell_text),
            Paragraph(f"<b>{obs.get('prediction', '')}</b>", cell_text),
            Paragraph(conf_str, cell_text),
            Paragraph(obs.get("severity", "").split(" ")[0], cell_text),
            Paragraph(notes_full, cell_text)
        ]
        table_rows.append(row)
        
    obs_table = Table(table_rows, colWidths=[75, 55, 100, 50, 65, 195])
    obs_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), primary_color),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#f9fbe7")]),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e0e0e0")),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))
    elements.append(obs_table)
    elements.append(Spacer(1, 8))

    # 4. Smart Irrigation & Actuator Audit Trail
    if irrigation_actions:
        elements.append(Paragraph("Smart Irrigation & Water Accounting Audit Trail", section_heading))
        irrig_headers = [
            Paragraph("Timestamp", cell_header),
            Paragraph("Zone", cell_header),
            Paragraph("Action", cell_header),
            Paragraph("Mode", cell_header),
            Paragraph("Duration", cell_header),
            Paragraph("Water (Liters)", cell_header),
            Paragraph("Triggered By", cell_header)
        ]
        irrig_rows = [irrig_headers]
        for act in irrigation_actions[:8]:
            irrig_rows.append([
                Paragraph(act.get("timestamp", "")[:16], cell_text),
                Paragraph(act.get("zone", "").split(" ")[0], cell_text),
                Paragraph(f"<b>{act.get('action', '')}</b>", cell_text),
                Paragraph(act.get("mode", ""), cell_text),
                Paragraph(f"{act.get('duration_seconds', 0):.0f}s", cell_text),
                Paragraph(f"{act.get('water_consumed_liters', 0):.1f} L", cell_text),
                Paragraph(act.get("triggered_by", "")[:25], cell_text)
            ])
        irrig_table = Table(irrig_rows, colWidths=[80, 65, 55, 65, 55, 65, 155])
        irrig_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), secondary_color),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#e0e0e0")),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        elements.append(irrig_table)
        elements.append(Spacer(1, 8))
    
    # 5. Formal Certification & Disclaimers
    elements.append(Paragraph("Academic & Industrial Certification Protocol", section_heading))
    disclaimer_body = (
        "<b>Industry 4.0 Compliance Notice:</b> This audit report was compiled autonomously by the TurmericSense Cyber-Physical platform. "
        "Diagnostic evaluations leverage MobileNetV2 transfer learning with 97.50% verified holdout test accuracy across 5 distinct classes: "
        "Dry Leaf, Healthy Leaf, Leaf Blotch (Taphrina maculans), Rhizome Disease (Pythium soft rot), and Rhizome Healthy. "
        "Closed-loop irrigation automation utilizes hysteresis control (45% start / 70% stop threshold) to conserve water and prevent root drowning. "
        "All telemetry nodes are simulated edge prototypes communicating via standard MQTT/HTTP payload formats."
    )
    elements.append(Paragraph(disclaimer_body, disclaimer_text))
    elements.append(Spacer(1, 10))
    
    # Signature line
    sig_data = [
        [
            Paragraph("<b>Farm Agronomist / Student Researcher</b><br/><br/>___________________________", cell_text),
            Paragraph("<b>Faculty Project Evaluator / Guide</b><br/><br/>___________________________", cell_text)
        ]
    ]
    sig_table = Table(sig_data, colWidths=[270, 270])
    sig_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(sig_table)
    
    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()

if __name__ == "__main__":
    from src.database import get_observations, get_sensor_logs, get_irrigation_history
    obs = get_observations()
    logs = get_sensor_logs()
    irrig = get_irrigation_history()
    csv_bytes = generate_csv_report(obs)
    pdf_bytes = generate_pdf_report(obs, sensor_logs=logs, irrigation_actions=irrig)
    print(f"Generated CSV ({len(csv_bytes)} chars) and PDF ({len(pdf_bytes)} bytes).")
