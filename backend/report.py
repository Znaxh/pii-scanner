from __future__ import annotations

import io
from collections import Counter, defaultdict
from datetime import datetime, timezone
from typing import Dict, List

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def mask_sample(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 4:
        return "*" * len(value)
    return value[:2] + "*" * (len(value) - 4) + value[-2:]


def compute_compliance_status(severity_counts: Dict[str, int]) -> str:
    if severity_counts.get("HIGH", 0) > 0:
        return "NON-COMPLIANT"
    if severity_counts.get("MEDIUM", 0) > 0:
        return "NEEDS REVIEW"
    return "COMPLIANT"


def compute_risk_score(severity_counts: Dict[str, int]) -> int:
    score = severity_counts.get("HIGH", 0) * 10 + severity_counts.get("MEDIUM", 0) * 5 + severity_counts.get("LOW", 0)
    return min(100, score)


def recommendation_for_entity(entity_type: str) -> str:
    mapping = {
        "IN_AADHAAR": "Use irreversible masking and restrict access to Aadhaar data under least-privilege controls.",
        "IN_PAN": "Mask PAN identifiers, enforce role-based access, and log all access events for audits.",
        "IN_PASSPORT": "Redact passport numbers in shared documents and apply strict retention timelines.",
        "CREDIT_CARD": "Tokenize card numbers and avoid storing full PAN data where not required.",
        "EMAIL_ADDRESS": "Minimize email exposure in exports and encrypt data at rest and in transit.",
        "PHONE_NUMBER": "Mask mobile numbers and require explicit purpose limitation for processing.",
        "IP_ADDRESS": "Treat IPs as personal data; pseudonymize where possible and limit retention.",
    }
    return mapping.get(entity_type, "Apply data minimization, masking, and purpose-limited retention controls.")


def build_report(scan_payload: Dict) -> Dict:
    filename = scan_payload.get("filename", "unknown")
    violations: List[Dict] = scan_payload.get("violations", [])
    timestamp = datetime.now(timezone.utc).isoformat()

    severity_counts = Counter(v.get("severity", "LOW") for v in violations)
    entity_groups = defaultdict(list)
    for violation in violations:
        entity_groups[violation.get("entity_type", "UNKNOWN")].append(violation)

    violations_table = []
    recommendations = {}
    for entity_type, items in sorted(entity_groups.items(), key=lambda x: len(x[1]), reverse=True):
        sample_text = mask_sample(items[0].get("text", "")) if items else ""
        severity = items[0].get("severity", "LOW") if items else "LOW"
        violations_table.append(
            {
                "entity_type": entity_type,
                "severity": severity,
                "count": len(items),
                "sample": sample_text,
            }
        )
        recommendations[entity_type] = recommendation_for_entity(entity_type)

    compliance_status = compute_compliance_status(severity_counts)
    risk_score = compute_risk_score(severity_counts)

    return {
        "scan_summary": {
            "filename": filename,
            "scan_timestamp": timestamp,
            "total_violations": len(violations),
            "severity_breakdown": {
                "HIGH": severity_counts.get("HIGH", 0),
                "MEDIUM": severity_counts.get("MEDIUM", 0),
                "LOW": severity_counts.get("LOW", 0),
            },
        },
        "dpdp_compliance_status": compliance_status,
        "risk_score": risk_score,
        "violations_table": violations_table,
        "remediation_recommendations": recommendations,
    }


def generate_pdf_report(report_data: Dict) -> bytes:
    buffer = io.BytesIO()
    document = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    summary = report_data["scan_summary"]
    story.append(Paragraph("PII Compliance Scan Report", styles["Title"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Filename: {summary['filename']}", styles["Normal"]))
    story.append(Paragraph(f"Scan Timestamp: {summary['scan_timestamp']}", styles["Normal"]))
    story.append(Paragraph(f"Total Violations: {summary['total_violations']}", styles["Normal"]))
    story.append(Paragraph(f"Compliance Status: {report_data['dpdp_compliance_status']}", styles["Normal"]))
    story.append(Paragraph(f"Risk Score: {report_data['risk_score']}/100", styles["Normal"]))
    story.append(Spacer(1, 12))

    table_data = [["Entity Type", "Severity", "Count", "Sample"]]
    for row in report_data["violations_table"]:
        table_data.append([row["entity_type"], row["severity"], row["count"], row["sample"]])

    table = Table(table_data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ]
        )
    )
    story.append(table)
    story.append(Spacer(1, 12))

    story.append(Paragraph("Remediation Recommendations", styles["Heading2"]))
    for entity, recommendation in report_data["remediation_recommendations"].items():
        story.append(Paragraph(f"{entity}: {recommendation}", styles["Normal"]))

    document.build(story)
    return buffer.getvalue()
