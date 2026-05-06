import { useMemo, useState } from "react";
import { Violation } from "../types";

interface Props {
  violations: Violation[];
}

const badgeClass: Record<string, string> = {
  HIGH: "bg-red-100 text-red-700",
  MEDIUM: "bg-amber-100 text-amber-700",
  LOW: "bg-emerald-100 text-emerald-700",
};

const maskValue = (value: string) => {
  if (!value) return "";
  if (value.length <= 4) return "*".repeat(value.length);
  return `${value.slice(0, 2)}${"*".repeat(value.length - 4)}${value.slice(-2)}`;
};

const ViolationCard = ({ violations }: Props) => {
  const grouped = useMemo(() => {
    const groups: Record<string, Violation[]> = {};
    for (const violation of violations) {
      if (!groups[violation.entity_type]) groups[violation.entity_type] = [];
      groups[violation.entity_type].push(violation);
    }
    return groups;
  }, [violations]);

  const [open, setOpen] = useState<Record<string, boolean>>({});

  return (
    <div className="space-y-3">
      {Object.entries(grouped).map(([entity, items]) => (
        <div key={entity} className="rounded-lg border bg-white p-3 shadow-sm">
          <button
            type="button"
            className="flex w-full items-center justify-between"
            onClick={() => setOpen((prev) => ({ ...prev, [entity]: !prev[entity] }))}
          >
            <span className="font-semibold text-slate-800">
              {entity} ({items.length})
            </span>
            <span className="text-sm text-slate-500">{open[entity] ? "Collapse" : "Expand"}</span>
          </button>
          {open[entity] && (
            <div className="mt-3 space-y-2">
              {items.map((violation, idx) => (
                <div key={`${entity}-${idx}`} className="rounded border bg-slate-50 p-3 text-sm">
                  <div className="mb-2 flex gap-2">
                    <span className="rounded px-2 py-1 text-xs font-semibold bg-slate-200 text-slate-700">
                      {violation.entity_type}
                    </span>
                    <span className={`rounded px-2 py-1 text-xs font-semibold ${badgeClass[violation.severity]}`}>
                      {violation.severity}
                    </span>
                  </div>
                  <p>
                    <span className="font-semibold">Masked preview:</span> {maskValue(violation.text)}
                  </p>
                  <p>
                    <span className="font-semibold">Line:</span> {violation.line_number}
                  </p>
                </div>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  );
};

export default ViolationCard;
