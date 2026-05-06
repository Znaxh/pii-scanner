export type Severity = "HIGH" | "MEDIUM" | "LOW";

export interface Violation {
  entity_type: string;
  text: string;
  start: number;
  end: number;
  score: number;
  severity: Severity;
  line_number: number;
}

export interface ScanData {
  filename: string;
  file_type: string;
  total_violations: number;
  violations: Violation[];
}

export interface ApiEnvelope<T> {
  success: boolean;
  data: T;
  error: string | null;
}
