# PII Compliance Scanner

A full-stack data privacy tool that scans uploaded documents and structured datasets for Personally Identifiable Information (PII), generates DPDP Act 2023-aligned compliance reports, and provides redaction/masking exports.

## Features

- FastAPI backend with Presidio-based PII detection and custom Indian identifier recognizers.
- React + TypeScript frontend dashboard with severity summaries and entity-wise charting.
- File scanning support: PDF, TXT, CSV, DOCX (plus backend parsing support for XLS/XLSX).
- Redaction export via `/redact` with entity-specific `[REDACTED - ENTITY_TYPE]` placeholders.
- Compliance report export in both PDF and JSON formats.
- DPDP-oriented risk scoring and compliance status classification.

## Project Structure

```text
pii-scanner/
├── backend/
│   ├── main.py
│   ├── scanner.py
│   ├── report.py
│   ├── redactor.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── FileUpload.tsx
│   │   │   ├── ScanProgress.tsx
│   │   │   ├── ResultsDashboard.tsx
│   │   │   ├── ViolationCard.tsx
│   │   │   └── ExportButtons.tsx
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   └── tailwind.config.js
└── sample-data/
    └── demo.txt
```

## Backend Setup (using uv venv)

From `pii-scanner/`:

```bash
uv venv
source .venv/bin/activate
uv pip install -r backend/requirements.txt
python -m spacy download en_core_web_lg
```

Run backend on port `8000`:

```bash
uvicorn backend.main:app --reload --port 8000
```

## Frontend Setup

From `pii-scanner/frontend/`:

```bash
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

## API Endpoints

- `GET /health`
- `POST /scan` (multipart file upload)
- `POST /redact` (multipart file + `results_json` or `violations_json`)
- `POST /report/pdf` (JSON body)
- `POST /report/json` (JSON body)

All JSON API responses use:

```json
{
  "success": true,
  "data": {},
  "error": null
}
```

## Example DPDP-Aligned Use Case

1. Upload `sample-data/demo.txt`.
2. Scanner identifies PII entities such as PAN, Aadhaar, phone, email, and IP.
3. Dashboard displays severity distribution and risk score.
4. Export PDF report to support compliance review evidence.
5. Download redacted file before sharing data internally or externally.

This workflow helps enforce data minimization, controlled processing, and safer handling practices expected under India's DPDP Act 2023.

## Notes

- PDF redaction is best-effort and relies on text matching in extracted PDF content.
- For production use, add stronger auth, audit logging, encryption, and storage governance.
