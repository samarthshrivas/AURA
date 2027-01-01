"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";

import { ApiError, createRun } from "@/lib/api/client";
import type { RunSummary } from "@/types/run";

import { INITIAL_VALUES, validateForm, type FormErrors, type FormValues } from "./validation";

const INPUT_CLASS =
  "mt-1 w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 focus-visible:outline-2 focus-visible:outline-offset-0 focus-visible:outline-slate-900";
const LABEL_CLASS = "block text-sm font-medium text-slate-800";

export function TaskCreateForm() {
  const [values, setValues] = useState<FormValues>(INITIAL_VALUES);
  const [errors, setErrors] = useState<FormErrors>({});
  const [submitting, setSubmitting] = useState(false);
  const [apiError, setApiError] = useState<string | null>(null);
  const [created, setCreated] = useState<RunSummary | null>(null);

  function update<K extends keyof FormValues>(key: K, value: FormValues[K]) {
    setValues((prev) => ({ ...prev, [key]: value }));
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setApiError(null);
    const result = validateForm(values);
    setErrors(result.errors);
    if (!result.payload) return;

    setSubmitting(true);
    try {
      setCreated(await createRun(result.payload));
    } catch (error) {
      setApiError(error instanceof ApiError ? error.message : "Unexpected error creating run.");
    } finally {
      setSubmitting(false);
    }
  }

  if (created) {
    return (
      <section className="max-w-2xl rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-lg font-semibold text-slate-900">Run created</h2>
        <p className="mt-2 text-sm text-slate-600">
          Run <code className="rounded bg-slate-100 px-1 py-0.5">{created.id}</code> is{" "}
          {created.status}.
        </p>
        <Link
          href="/runs"
          className="mt-4 inline-flex rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800"
        >
          View runs
        </Link>
      </section>
    );
  }

  return (
    <form onSubmit={handleSubmit} noValidate className="max-w-2xl space-y-5 rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
      <div>
        <label htmlFor="objective" className={LABEL_CLASS}>
          Research objective
        </label>
        <textarea
          id="objective"
          rows={4}
          value={values.objective}
          onChange={(e) => update("objective", e.target.value)}
          aria-invalid={Boolean(errors.objective)}
          aria-describedby={errors.objective ? "objective-error" : undefined}
          className={INPUT_CLASS}
          placeholder="Compare open-source LLMs under 10B parameters"
        />
        {errors.objective && (
          <p id="objective-error" className="mt-1 text-sm text-red-700">
            {errors.objective}
          </p>
        )}
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label htmlFor="depth" className={LABEL_CLASS}>
            Depth
          </label>
          <select
            id="depth"
            value={values.depth}
            onChange={(e) => update("depth", e.target.value as FormValues["depth"])}
            className={INPUT_CLASS}
          >
            <option value="quick">Quick</option>
            <option value="standard">Standard</option>
            <option value="deep">Deep</option>
          </select>
        </div>
        <div>
          <label htmlFor="output_format" className={LABEL_CLASS}>
            Output format
          </label>
          <select
            id="output_format"
            value={values.output_format}
            onChange={(e) => update("output_format", e.target.value as FormValues["output_format"])}
            className={INPUT_CLASS}
          >
            <option value="technical_report">Technical report</option>
            <option value="brief">Brief</option>
            <option value="comparison">Comparison</option>
          </select>
        </div>
      </div>

      <fieldset className="grid gap-4 sm:grid-cols-3">
        <legend className="text-sm font-medium text-slate-800">Budgets</legend>
        {(
          [
            ["max_sources", "Max sources"],
            ["max_steps", "Max steps"],
            ["max_runtime_seconds", "Max seconds"],
          ] as const
        ).map(([key, label]) => (
          <div key={key}>
            <label htmlFor={key} className="block text-xs font-medium text-slate-700">
              {label}
            </label>
            <input
              id={key}
              type="number"
              value={values[key]}
              onChange={(e) => update(key, e.target.value)}
              aria-invalid={Boolean(errors[key])}
              className={INPUT_CLASS}
            />
            {errors[key] && <p className="mt-1 text-xs text-red-700">{errors[key]}</p>}
          </div>
        ))}
      </fieldset>

      {apiError && (
        <p role="alert" className="rounded-md bg-red-50 px-3 py-2 text-sm text-red-800">
          {apiError}
        </p>
      )}

      <button
        type="submit"
        disabled={submitting}
        className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
      >
        {submitting ? "Creating run…" : "Create research run"}
      </button>
    </form>
  );
}
