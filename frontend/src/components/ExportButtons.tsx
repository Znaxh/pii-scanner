import { ScanData } from "../types";

interface Props {
  file: File | null;
  scanData: ScanData;
}

const API_URL = "http://localhost:8000";

const downloadBlob = (blob: Blob, filename: string) => {
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
};

const ExportButtons = ({ file, scanData }: Props) => {
  const onRedact = async () => {
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    formData.append("results_json", JSON.stringify(scanData));

    const response = await fetch(`${API_URL}/redact`, {
      method: "POST",
      body: formData,
    });
    if (!response.ok) {
      throw new Error("Redaction failed");
    }
    const blob = await response.blob();
    downloadBlob(blob, `redacted_${file.name}.txt`);
  };

  const onReportPdf = async () => {
    const response = await fetch(`${API_URL}/report/pdf`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(scanData),
    });
    if (!response.ok) {
      throw new Error("PDF export failed");
    }
    const blob = await response.blob();
    downloadBlob(blob, "compliance_report.pdf");
  };

  const onReportJson = async () => {
    const response = await fetch(`${API_URL}/report/json`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(scanData),
    });
    const payload = await response.json();
    if (!response.ok || !payload.success) {
      throw new Error(payload.error ?? "JSON export failed");
    }
    const blob = new Blob([JSON.stringify(payload.data, null, 2)], { type: "application/json" });
    downloadBlob(blob, "compliance_report.json");
  };

  return (
    <div className="flex flex-wrap gap-3">
      <button className="rounded bg-slate-700 px-4 py-2 text-sm font-semibold text-white" onClick={onRedact}>
        Download Redacted File
      </button>
      <button className="rounded bg-blue-700 px-4 py-2 text-sm font-semibold text-white" onClick={onReportPdf}>
        Export PDF Report
      </button>
      <button className="rounded bg-emerald-700 px-4 py-2 text-sm font-semibold text-white" onClick={onReportJson}>
        Export JSON Report
      </button>
    </div>
  );
};

export default ExportButtons;
