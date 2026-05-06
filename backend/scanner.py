from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Dict, List

import fitz
import pandas as pd
from docx import Document
from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer, RecognizerResult

ENTITY_TYPES = [
    "PERSON",
    "EMAIL_ADDRESS",
    "PHONE_NUMBER",
    "LOCATION",
    "IN_AADHAAR",
    "IN_PAN",
    "IN_PASSPORT",
    "CREDIT_CARD",
    "IBAN_CODE",
    "DATE_TIME",
    "NRP",
    "URL",
    "IP_ADDRESS",
]

HIGH_SEVERITY = {"IN_AADHAAR", "IN_PAN", "IN_PASSPORT", "CREDIT_CARD"}
MEDIUM_SEVERITY = {"PHONE_NUMBER", "EMAIL_ADDRESS", "IP_ADDRESS"}
LOW_SEVERITY = {"PERSON", "LOCATION", "DATE_TIME", "URL"}


@dataclass
class ParsedFile:
    text: str
    lines: List[str]


def _get_line_number(text: str, start_idx: int) -> int:
    return text.count("\n", 0, max(start_idx, 0)) + 1


def _severity_for(entity_type: str) -> str:
    if entity_type in HIGH_SEVERITY:
        return "HIGH"
    if entity_type in MEDIUM_SEVERITY:
        return "MEDIUM"
    if entity_type in LOW_SEVERITY:
        return "LOW"
    return "LOW"


def _build_analyzer() -> AnalyzerEngine:
    analyzer = AnalyzerEngine()

    aadhaar_pattern = Pattern(
        name="aadhaar_pattern",
        regex=r"\b[2-9]{1}[0-9]{3}\s[0-9]{4}\s[0-9]{4}\b",
        score=0.85,
    )
    pan_pattern = Pattern(
        name="pan_pattern",
        regex=r"\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b",
        score=0.9,
    )

    aadhaar_recognizer = PatternRecognizer(
        supported_entity="IN_AADHAAR", patterns=[aadhaar_pattern]
    )
    pan_recognizer = PatternRecognizer(supported_entity="IN_PAN", patterns=[pan_pattern])

    analyzer.registry.add_recognizer(aadhaar_recognizer)
    analyzer.registry.add_recognizer(pan_recognizer)
    return analyzer


analyzer_engine = _build_analyzer()


def parse_uploaded_content(file_bytes: bytes, extension: str) -> ParsedFile:
    ext = extension.lower()
    text = ""

    if ext == ".txt":
        text = file_bytes.decode("utf-8", errors="ignore")
    elif ext == ".pdf":
        with fitz.open(stream=file_bytes, filetype="pdf") as doc:
            page_text = [page.get_text("text") for page in doc]
        text = "\n".join(page_text)
    elif ext == ".csv":
        df = pd.read_csv(io.BytesIO(file_bytes))
        text = df.to_csv(index=False)
    elif ext in {".xlsx", ".xls"}:
        df = pd.read_excel(io.BytesIO(file_bytes))
        text = df.to_csv(index=False)
    elif ext == ".docx":
        doc = Document(io.BytesIO(file_bytes))
        text = "\n".join(paragraph.text for paragraph in doc.paragraphs)
    else:
        raise ValueError("Unsupported file type")

    return ParsedFile(text=text, lines=text.splitlines() if text else [])


def scan_text(text: str) -> List[Dict]:
    if not text.strip():
        return []

    analysis_results: List[RecognizerResult] = analyzer_engine.analyze(
        text=text,
        language="en",
        entities=ENTITY_TYPES,
    )

    violations = []
    for result in analysis_results:
        snippet = text[result.start : result.end]
        violations.append(
            {
                "entity_type": result.entity_type,
                "text": snippet,
                "start": result.start,
                "end": result.end,
                "score": round(float(result.score), 4),
                "severity": _severity_for(result.entity_type),
                "line_number": _get_line_number(text, result.start),
            }
        )

    return violations
