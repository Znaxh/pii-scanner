import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ScanData, Violation } from "../types";
import ViolationCard from "./ViolationCard";

interface Props {
  scanData: ScanData;
  reportData: {
    dpdp_compliance_status: string;
    risk_score: number;
  } | null;
}

const countBySeverity = (violations: Violation[]) =>
  violations.reduce(
    (acc, current) => {
      acc[current.severity] += 1;
      return acc;
    },
    { HIGH: 0, MEDIUM: 0, LOW: 0 }
  );

const complianceClass: Record<string, string> = {
  "NON-COMPLIANT": "bg-red-100 text-red-700",
  "NEEDS REVIEW": "bg-amber-100 text-amber-700",
  COMPLIANT: "bg-emerald-100 text-emerald-700",
};

const ResultsDashboard = ({ scanData, reportData }: Props) => {
  const severity = countBySeverity(scanData.violations);
  const byEntity = Object.entries(
    scanData.violations.reduce((acc: Record<string, number>, violation) => {
      acc[violation.entity_type] = (acc[violation.entity_type] ?? 0) + 1;
      return acc;
    }, {})
  ).map(([entity, count]) => ({ entity, count }));

  const compliance = reportData?.dpdp_compliance_status ?? "NEEDS REVIEW";
  const riskScore = reportData?.risk_score ?? 0;

  return (
    <div className="space-y-5">
      <div className="grid grid-cols-1 gap-3 md:grid-cols-5">
        <div className="rounded-lg bg-white p-4 shadow-sm">
          <p className="text-sm text-slate-500">Total Violations</p>
          <p className="text-2xl font-bold">{scanData.total_violations}</p>
        </div>
        <div className="rounded-lg bg-red-50 p-4 shadow-sm">
          <p className="text-sm text-red-600">High</p>
          <p className="text-2xl font-bold text-red-700">{severity.HIGH}</p>
        </div>
        <div className="rounded-lg bg-amber-50 p-4 shadow-sm">
          <p className="text-sm text-amber-600">Medium</p>
          <p className="text-2xl font-bold text-amber-700">{severity.MEDIUM}</p>
        </div>
        <div className="rounded-lg bg-emerald-50 p-4 shadow-sm">
          <p className="text-sm text-emerald-600">Low</p>
          <p className="text-2xl font-bold text-emerald-700">{severity.LOW}</p>
        </div>
        <div className="rounded-lg bg-white p-4 shadow-sm">
          <p className="text-sm text-slate-500">Risk Score</p>
          <p className="text-2xl font-bold">{riskScore}/100</p>
        </div>
      </div>

      <div className="flex items-center gap-3">
        <span className="text-sm font-semibold text-slate-600">DPDP Act Status:</span>
        <span className={`rounded px-3 py-1 text-sm font-semibold ${complianceClass[compliance]}`}>
          {compliance}
        </span>
      </div>

      <div className="rounded-lg border bg-white p-4 shadow-sm">
        <h3 className="mb-3 text-lg font-semibold">Violations by Entity Type</h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={byEntity}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="entity" />
              <YAxis />
              <Tooltip />
              <Bar dataKey="count" fill="#2563eb" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="max-h-96 overflow-y-auto">
        <ViolationCard violations={scanData.violations} />
      </div>
    </div>
  );
};

export default ResultsDashboard;
