import { useMemo, useState } from "react";

interface Props {
  onScan: (file: File) => Promise<void>;
  isScanning: boolean;
}

const ACCEPTED_EXTENSIONS = [".pdf", ".txt", ".csv", ".docx"];

const FileUpload = ({ onScan, isScanning }: Props) => {
  const [file, setFile] = useState<File | null>(null);
  const [error, setError] = useState<string | null>(null);

  const acceptAttr = useMemo(() => ACCEPTED_EXTENSIONS.join(","), []);

  const validate = (candidate: File) => {
    const ext = `.${candidate.name.split(".").pop()?.toLowerCase() ?? ""}`;
    if (!ACCEPTED_EXTENSIONS.includes(ext)) {
      setError("Unsupported file type. Please upload PDF, TXT, CSV or DOCX.");
      return false;
    }
    setError(null);
    return true;
  };

  const onSelectFile = (candidate: File | null) => {
    if (!candidate) return;
    if (validate(candidate)) {
      setFile(candidate);
    }
  };

  return (
    <div className="rounded-lg border bg-white p-5 shadow-sm">
      <label
        className="flex min-h-40 cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed border-slate-300 p-6 text-center hover:border-blue-500"
        onDragOver={(event) => event.preventDefault()}
        onDrop={(event) => {
          event.preventDefault();
          onSelectFile(event.dataTransfer.files?.[0] ?? null);
        }}
      >
        <input
          className="hidden"
          type="file"
          accept={acceptAttr}
          onChange={(event) => onSelectFile(event.target.files?.[0] ?? null)}
        />
        <p className="text-lg font-medium text-slate-800">Drag and drop file here</p>
        <p className="text-sm text-slate-500">or click to browse</p>
        <p className="mt-2 text-xs text-slate-500">Accepted: .pdf, .txt, .csv, .docx</p>
      </label>

      {file && (
        <div className="mt-4 rounded-md bg-slate-50 p-3 text-sm">
          <p>
            <span className="font-semibold">Selected:</span> {file.name}
          </p>
          <p>
            <span className="font-semibold">Size:</span> {(file.size / 1024).toFixed(2)} KB
          </p>
        </div>
      )}

      {error && <p className="mt-3 text-sm text-red-600">{error}</p>}

      <button
        type="button"
        disabled={!file || isScanning}
        onClick={() => file && onScan(file)}
        className="mt-4 rounded-md bg-blue-600 px-4 py-2 text-sm font-semibold text-white disabled:cursor-not-allowed disabled:bg-slate-400"
      >
        {isScanning ? "Scanning..." : "Upload & Scan"}
      </button>
    </div>
  );
};

export default FileUpload;
