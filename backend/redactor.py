from __future__ import annotations

import io
from typing import Dict, List

import fitz
import pandas as pd
from docx import Document


def _redact_text_content(text: str, violations: List[Dict]) -> str:
    if not violations:
        return text

    sorted_violations = sorted(
        [v for v in violations if isinstance(v.get("start"), int) and isinstance(v.get("end"), int)],
        key=lambda x: x["start"],
        reverse=True,
    )

    redacted = text
    for violation in sorted_violations:
        start = max(0, violation["start"])
        end = min(len(redacted), violation["end"])
        if start >= end:
            continue
        replacement = f"[REDACTED - {violation.get('entity_type', 'PII')}]"
        redacted = redacted[:start] + replacement + redacted[end:]

    return redacted


def _redact_pdf_bytes(file_bytes: bytes, violations: List[Dict]) -> bytes:
    if not violations:
        return file_bytes

    with fitz.open(stream=file_bytes, filetype="pdf") as doc:
        for page in doc:
            for violation in violations:
                pii_text = (violation.get("text") or "").strip()
                entity = violation.get("entity_type", "PII")
                if not pii_text:
                    continue
                rects = page.search_for(pii_text)
                for rect in rects:
                    page.add_redact_annot(rect, text=f"[REDACTED - {entity}]")
            page.apply_redactions()

        output = io.BytesIO()
        doc.save(output)
        return output.getvalue()


def redact_file(file_bytes: bytes, filename: str, extension: str, violations: List[Dict]) -> bytes:
    ext = extension.lower()

    if ext == ".pdf":
        return _redact_pdf_bytes(file_bytes, violations)

    if ext == ".txt":
        text = file_bytes.decode("utf-8", errors="ignore")
        return _redact_text_content(text, violations).encode("utf-8")

    if ext == ".csv":
        df = pd.read_csv(io.BytesIO(file_bytes))
        text = df.to_csv(index=False)
        return _redact_text_content(text, violations).encode("utf-8")

    if ext in {".xlsx", ".xls"}:
        df = pd.read_excel(io.BytesIO(file_bytes))
        text = df.to_csv(index=False)
        return _redact_text_content(text, violations).encode("utf-8")

    if ext == ".docx":
        doc = Document(io.BytesIO(file_bytes))
        text = "\n".join(paragraph.text for paragraph in doc.paragraphs)
        redacted_text = _redact_text_content(text, violations)
        return redacted_text.encode("utf-8")

    raise ValueError(f"Unsupported file type for redaction: {extension}")
