from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response, StreamingResponse

from .redactor import redact_file
from .report import build_report, generate_pdf_report
from .scanner import parse_uploaded_content, scan_text

app = FastAPI(title="PII Compliance Scanner")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".csv", ".xlsx", ".xls", ".docx"}


def envelope(success: bool, data: Any = None, error: str | None = None) -> Dict[str, Any]:
    return {"success": success, "data": data, "error": error}


def _extract_extension(filename: str) -> str:
    return Path(filename).suffix.lower()


@app.get("/health")
async def health() -> Dict[str, Any]:
    return envelope(True, {"status": "ok"}, None)


@app.post("/scan")
async def scan(file: UploadFile = File(...)) -> JSONResponse:
    try:
        extension = _extract_extension(file.filename or "")
        if extension not in SUPPORTED_EXTENSIONS:
            return JSONResponse(
                status_code=400,
                content=envelope(False, None, f"Unsupported file type: {extension or 'unknown'}"),
            )

        file_bytes = await file.read()
        parsed = parse_uploaded_content(file_bytes, extension)
        violations = scan_text(parsed.text)

        return JSONResponse(
            content=envelope(
                True,
                {
                    "filename": file.filename,
                    "file_type": extension,
                    "total_violations": len(violations),
                    "violations": violations,
                },
                None,
            )
        )
    except Exception as exc:
        return JSONResponse(status_code=500, content=envelope(False, None, str(exc)))


@app.post("/redact", response_model=None)
async def redact(
    file: UploadFile = File(...),
    results_json: str | None = Form(default=None),
    violations_json: str | None = Form(default=None),
) -> Response:
    try:
        extension = _extract_extension(file.filename or "")
        if extension not in SUPPORTED_EXTENSIONS:
            return JSONResponse(status_code=400, content=envelope(False, None, "Unsupported file type"))

        violations_payload = results_json or violations_json
        if not violations_payload:
            return JSONResponse(status_code=400, content=envelope(False, None, "Missing results_json or violations_json"))

        parsed_payload = json.loads(violations_payload)
        violations: List[Dict] = parsed_payload.get("violations", parsed_payload if isinstance(parsed_payload, list) else [])

        file_bytes = await file.read()
        redacted_bytes = redact_file(file_bytes, file.filename or "file", extension, violations)
        out_filename = f"redacted_{Path(file.filename or 'file').stem}{'.pdf' if extension == '.pdf' else '.txt'}"

        return StreamingResponse(
            iter([redacted_bytes]),
            media_type="application/octet-stream",
            headers={"Content-Disposition": f'attachment; filename="{out_filename}"'},
        )
    except Exception as exc:
        return JSONResponse(status_code=500, content=envelope(False, None, str(exc)))


@app.post("/report/json")
async def report_json(payload: Dict[str, Any]) -> JSONResponse:
    try:
        report_data = build_report(payload)
        return JSONResponse(content=envelope(True, report_data, None))
    except Exception as exc:
        return JSONResponse(status_code=500, content=envelope(False, None, str(exc)))


@app.post("/report/pdf", response_model=None)
async def report_pdf(payload: Dict[str, Any]) -> Response:
    try:
        report_data = build_report(payload)
        pdf_bytes = generate_pdf_report(report_data)
        return StreamingResponse(
            iter([pdf_bytes]),
            media_type="application/pdf",
            headers={"Content-Disposition": 'attachment; filename="compliance_report.pdf"'},
        )
    except Exception as exc:
        return JSONResponse(status_code=500, content=envelope(False, None, str(exc)))
