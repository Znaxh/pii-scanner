const ScanProgress = () => {
  return (
    <div className="flex items-center gap-3 rounded-lg border bg-white p-4 shadow-sm">
      <div className="h-6 w-6 animate-spin rounded-full border-2 border-blue-600 border-t-transparent" />
      <p className="text-sm text-slate-700">Scanning for PII entities...</p>
    </div>
  );
};

export default ScanProgress;
