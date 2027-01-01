import type {
  CreateRunRequest,
  ResearchReport,
  RunDetail,
  RunListResponse,
  RunSummary,
  SourcesResponse,
} from "@/types/run";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
    });
  } catch {
    throw new ApiError("Cannot reach the AURA backend. Is it running?", 0);
  }
  if (!response.ok) {
    throw new ApiError(`Request failed (${response.status})`, response.status);
  }
  return (await response.json()) as T;
}

export function createRun(payload: CreateRunRequest): Promise<RunSummary> {
  return request<RunSummary>("/api/v1/runs", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function listRuns(limit = 20, offset = 0): Promise<RunListResponse> {
  return request<RunListResponse>(`/api/v1/runs?limit=${limit}&offset=${offset}`);
}

export function getRun(runId: string): Promise<RunDetail> {
  return request<RunDetail>(`/api/v1/runs/${encodeURIComponent(runId)}`);
}

export function cancelRun(runId: string): Promise<{ id: string; status: string }> {
  return request<{ id: string; status: string }>(
    `/api/v1/runs/${encodeURIComponent(runId)}/cancel`,
    { method: "POST" },
  );
}

export function getReport(runId: string): Promise<ResearchReport> {
  return request<ResearchReport>(`/api/v1/runs/${encodeURIComponent(runId)}/report`);
}

export function getSources(runId: string): Promise<SourcesResponse> {
  return request<SourcesResponse>(`/api/v1/runs/${encodeURIComponent(runId)}/sources`);
}
