import { useState } from "react";
import FileUpload from "./components/FileUpload";
import ScanProgress from "./components/ScanProgress";
import ResultsDashboard from "./components/ResultsDashboard";
import ExportButtons from "./components/ExportButtons";
import { ApiEnvelope, ScanData } from "./types";

const API_URL = "http://localhost:8000";

function App() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isScanning, setIsScanning] = useState(false);
  const [scanData, setScanData] = useState<ScanData | null>(null);
  const [reportData, setReportData] = useState<{ dpdp_compliance_status: string; risk_score: number } | null>(null);
  const [error, setError] = useState<string | null>(null);

  const onScan = async (file: File) => {
    setSelectedFile(file);
    setScanData(null);
    setReportData(null);
    setError(null);
    setIsScanning(true);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(`${API_URL}/scan`, {
        method: "POST",
        body: formData,
      });
      const payload: ApiEnvelope<ScanData> = await response.json();
      if (!response.ok || !payload.success) {
        throw new Error(payload.error ?? "Scan failed");
      }
      setScanData(payload.data);

      const reportResponse = await fetch(`${API_URL}/report/json`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload.data),
      });
      const reportPayload = await reportResponse.json();
      if (reportResponse.ok && reportPayload.success) {
        setReportData({
          dpdp_compliance_status: reportPayload.data.dpdp_compliance_status,
          risk_score: reportPayload.data.risk_score,
        });
      }
    } catch (scanError) {
      setError(scanError instanceof Error ? scanError.message : "Unexpected error");
    } finally {
      setIsScanning(false);
    }
  };

  return (
    <main className="mx-auto max-w-6xl space-y-6 p-6">
      <h1 className="text-3xl font-bold text-slate-900">PII Compliance Scanner</h1>
      <p className="text-sm text-slate-600">
        Scan documents for sensitive entities and generate DPDP Act 2023-aligned compliance outputs.
      </p>

      <FileUpload onScan={onScan} isScanning={isScanning} />
      {isScanning && <ScanProgress />}
      {error && <p className="rounded border border-red-300 bg-red-50 p-3 text-sm text-red-700">{error}</p>}

      {scanData && (
        <>
          <ExportButtons file={selectedFile} scanData={scanData} />
          <ResultsDashboard scanData={scanData} reportData={reportData} />
        </>
      )}
    </main>
  );
}

export default App;
