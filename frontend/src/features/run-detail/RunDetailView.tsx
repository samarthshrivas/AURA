"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";

import { ApiError, cancelRun, getRun } from "@/lib/api/client";
import type { RunDetail } from "@/types/run";

import { ReportAndSources } from "./ReportAndSources";

export function RunDetailView({ runId }: { runId: string }) {
  const [run, setRun] = useState<RunDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const errorMessage = (err: unknown) =>
    err instanceof ApiError && err.status === 404
      ? "Run not found."
      : err instanceof ApiError
        ? err.message
        : "Failed to load run.";

  const load = useCallback(async () => {
    setLoading(true);
    try {
      setRun(await getRun(runId));
      setError(null);
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setLoading(false);
    }
  }, [runId]);

  useEffect(() => {
    let active = true;
    getRun(runId)
      .then((detail) => {
        if (!active) return;
        setRun(detail);
        setError(null);
      })
      .catch((err: unknown) => {
        if (active) setError(errorMessage(err));
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [runId]);

  async function handleCancel() {
    setActionError(null);
    try {
      await cancelRun(runId);
      await load();
    } catch (err) {
      setActionError(err instanceof ApiError ? err.message : "Failed to cancel run.");
    }
  }

  if (loading) {
    return <p role="status" className="text-sm text-slate-600">Loading run…</p>;
  }

  if (error || !run) {
    return (
      <div role="alert" className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-800">
        <p>{error ?? "Run unavailable."}</p>
        <div className="mt-3 flex gap-3">
          <button
            type="button"
            onClick={() => void load()}
            className="rounded-md bg-red-800 px-3 py-1.5 text-white hover:bg-red-900"
          >
            Retry
          </button>
          <Link href="/runs" className="underline">
            Back to runs
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h1 className="text-xl font-semibold text-slate-900">{run.objective}</h1>
            <p className="mt-2 text-xs text-slate-500">
              {run.id} · {run.status} · created {run.created_at}
            </p>
          </div>
          {(run.status === "queued" || run.status === "running") && (
            <button
              type="button"
              onClick={() => void handleCancel()}
              className="rounded-md border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-100"
            >
              Cancel run
            </button>
          )}
        </div>
        {actionError && (
          <p role="alert" className="mt-3 rounded-md bg-red-50 px-3 py-2 text-sm text-red-800">
            {actionError}
          </p>
        )}
        <dl className="mt-6 grid gap-4 border-t border-slate-200 pt-4 text-sm sm:grid-cols-3">
          <div>
            <dt className="text-xs font-medium text-slate-500">Depth</dt>
            <dd className="mt-1 text-slate-900">{run.depth}</dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-slate-500">Output format</dt>
            <dd className="mt-1 text-slate-900">{run.output_format}</dd>
          </div>
          <div>
            <dt className="text-xs font-medium text-slate-500">Budgets</dt>
            <dd className="mt-1 text-slate-900">
              {run.constraints.max_sources} sources · {run.constraints.max_steps} steps ·{" "}
              {run.constraints.max_runtime_seconds}s
            </dd>
          </div>
        </dl>
      </div>

      <section className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-base font-medium text-slate-900">Plan</h2>
        {run.plan ? (
          <pre className="mt-3 overflow-x-auto rounded bg-slate-50 p-3 text-xs text-slate-800">
            {JSON.stringify(run.plan, null, 2)}
          </pre>
        ) : (
          <p className="mt-2 text-sm text-slate-600">No plan has been created yet.</p>
        )}
      </section>

      <ReportAndSources runId={run.id} />
    </div>
  );
}
