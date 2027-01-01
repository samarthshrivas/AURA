"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";

import { ApiError, cancelRun, listRuns } from "@/lib/api/client";
import type { RunSummary } from "@/types/run";

const STATUS_STYLES: Record<RunSummary["status"], string> = {
  queued: "bg-slate-100 text-slate-800",
  running: "bg-blue-100 text-blue-800",
  cancelled: "bg-amber-100 text-amber-800",
  completed: "bg-emerald-100 text-emerald-800",
  failed: "bg-red-100 text-red-800",
};

export function RunList() {
  const [runs, setRuns] = useState<RunSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const response = await listRuns();
      setError(null);
      setRuns(response.items);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load runs.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    let active = true;
    listRuns()
      .then((response) => {
        if (!active) return;
        setError(null);
        setRuns(response.items);
      })
      .catch((err: unknown) => {
        if (active) setError(err instanceof ApiError ? err.message : "Failed to load runs.");
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  async function handleCancel(runId: string) {
    setActionError(null);
    try {
      await cancelRun(runId);
      await load();
    } catch (err) {
      setActionError(err instanceof ApiError ? err.message : "Failed to cancel run.");
    }
  }

  if (loading) {
    return <p role="status" className="text-sm text-slate-600">Loading runs…</p>;
  }

  if (error) {
    return (
      <div role="alert" className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-800">
        <p>{error}</p>
        <button
          type="button"
          onClick={() => void load()}
          className="mt-2 rounded-md bg-red-800 px-3 py-1.5 text-white hover:bg-red-900"
        >
          Retry
        </button>
      </div>
    );
  }

  if (runs.length === 0) {
    return (
      <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-base font-medium text-slate-900">No runs yet</h2>
        <p className="mt-1 text-sm text-slate-600">Create your first research task to get started.</p>
        <Link
          href="/tasks/new"
          className="mt-4 inline-flex rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800"
        >
          New research task
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {actionError && (
        <p role="alert" className="rounded-md bg-red-50 px-3 py-2 text-sm text-red-800">
          {actionError}
        </p>
      )}
      <ul className="divide-y divide-slate-200 rounded-lg border border-slate-200 bg-white shadow-sm">
        {runs.map((run) => (
          <li key={run.id} className="flex flex-wrap items-center justify-between gap-3 p-4">
            <div className="min-w-0 flex-1">
              <Link
                href={`/runs/${run.id}`}
                className="font-medium text-slate-900 hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-slate-900"
              >
                {run.objective}
              </Link>
              <p className="mt-1 text-xs text-slate-500">
                {run.depth} · {run.output_format} · {run.created_at}
              </p>
            </div>
            <div className="flex items-center gap-3">
              <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${STATUS_STYLES[run.status]}`}>
                {run.status}
              </span>
              {(run.status === "queued" || run.status === "running") && (
                <button
                  type="button"
                  onClick={() => void handleCancel(run.id)}
                  className="rounded-md border border-slate-300 px-2.5 py-1 text-xs font-medium text-slate-700 hover:bg-slate-100"
                >
                  Cancel
                </button>
              )}
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
