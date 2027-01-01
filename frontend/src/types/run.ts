export type RunStatus = "queued" | "running" | "cancelled" | "completed" | "failed";
export type Depth = "quick" | "standard" | "deep";
export type OutputFormat = "technical_report" | "brief" | "comparison";

export interface RunConstraints {
  max_sources: number;
  max_steps: number;
  max_runtime_seconds: number;
}

export interface CreateRunRequest {
  objective: string;
  depth: Depth;
  output_format: OutputFormat;
  constraints: RunConstraints;
}

export interface RunSummary {
  id: string;
  status: RunStatus;
  objective: string;
  depth: Depth;
  output_format: OutputFormat;
  created_at: string;
  started_at: string | null;
  finished_at: string | null;
}

export interface RunDetail extends RunSummary {
  constraints: RunConstraints;
  plan: Record<string, unknown> | null;
  error_code: string | null;
}

export interface RunListResponse {
  items: RunSummary[];
  total: number;
  limit: number;
  offset: number;
}
