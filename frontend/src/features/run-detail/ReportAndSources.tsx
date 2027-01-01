"use client";

import { useEffect, useState } from "react";

import { ApiError, getReport, getSources } from "@/lib/api/client";
import type { ResearchReport, SourcesResponse } from "@/types/run";

export function ReportAndSources({ runId }: { runId: string }) {
  const [report, setReport] = useState<ResearchReport | null>(null);
  const [sources, setSources] = useState<SourcesResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    Promise.all([getReport(runId), getSources(runId)])
      .then(([reportData, sourcesData]) => {
        if (!active) return;
        setReport(reportData);
        setSources(sourcesData);
        setError(null);
      })
      .catch((err: unknown) => {
        if (active) {
          setError(
            err instanceof ApiError && err.status === 404
              ? "Report is not available yet."
              : err instanceof ApiError
                ? err.message
                : "Failed to load report and sources.",
          );
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [runId]);

  if (loading) {
    return <p role="status" className="text-sm text-slate-600">Loading report and sources…</p>;
  }

  if (error || !report || !sources) {
    return (
      <p role="status" className="rounded-lg border border-slate-200 bg-white p-4 text-sm text-slate-600">
        {error ?? "Report is not available yet."}
      </p>
    );
  }

  const sourceById = new Map(sources.sources.map((source) => [source.id, source]));

  return (
    <div className="grid gap-6 lg:grid-cols-3">
      <section className="space-y-4 lg:col-span-2 rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-base font-medium text-slate-900">Report</h2>
        <p className="text-sm text-slate-700">{report.summary}</p>
        {report.sections.map((section, index) => (
          <article key={`${section.title}-${index}`} className="border-t border-slate-100 pt-4">
            <h3 className="text-sm font-semibold text-slate-900">{section.title}</h3>
            <p className="mt-1 text-sm text-slate-700">{section.body}</p>
            <div className="mt-2 flex flex-wrap gap-2">
              {section.citations.map((citation) => {
                const source = sourceById.get(citation.source_id);
                return (
                  <a
                    key={citation.source_id}
                    href={source?.url ?? "#"}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="rounded bg-slate-100 px-2 py-1 text-xs font-medium text-slate-800 hover:bg-slate-200"
                  >
                    [{citation.source_id}] {source?.title ?? "Source"}
                  </a>
                );
              })}
            </div>
          </article>
        ))}
      </section>

      <aside className="space-y-4 rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-base font-medium text-slate-900">Sources &amp; evidence</h2>
        {sources.sources.length === 0 ? (
          <p className="text-sm text-slate-600">No sources collected yet.</p>
        ) : (
          <ul className="space-y-3">
            {sources.sources.map((source) => (
              <li key={source.id} className="border-t border-slate-100 pt-3 first:border-0 first:pt-0">
                <a
                  href={source.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-sm font-medium text-slate-900 hover:underline"
                >
                  {source.title ?? source.canonical_url}
                </a>
                <p className="mt-0.5 text-xs text-slate-500">{source.domain}</p>
                {sources.evidence
                  .filter((item) => item.source_id === source.id)
                  .map((item) => (
                    <p key={item.id} className="mt-2 rounded bg-slate-50 p-2 text-xs text-slate-700">
                      {item.snippet}
                    </p>
                  ))}
              </li>
            ))}
          </ul>
        )}
      </aside>
    </div>
  );
}
