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

export interface Citation {
  source_id: string;
  claim: string;
  snippet: string;
}

export interface ReportSection {
  title: string;
  body: string;
  citations: Citation[];
}

export interface ResearchReport {
  objective: string;
  summary: string;
  sections: ReportSection[];
  source_ids: string[];
}

export interface SourceRecord {
  id: string;
  run_id: string;
  url: string;
  canonical_url: string;
  title: string | null;
  domain: string | null;
  retrieved_at: string;
  published_at: string | null;
  content_hash: string;
  metadata: Record<string, unknown>;
}

export interface EvidenceRecord {
  id: string;
  source_id: string;
  snippet: string;
  location_hint: string | null;
  claim_relation: string | null;
}

export interface SourcesResponse {
  sources: SourceRecord[];
  evidence: EvidenceRecord[];
}
