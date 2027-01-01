import type { CreateRunRequest, Depth, OutputFormat } from "@/types/run";

export interface FormValues {
  objective: string;
  depth: Depth;
  output_format: OutputFormat;
  max_sources: string;
  max_steps: string;
  max_runtime_seconds: string;
}

export const INITIAL_VALUES: FormValues = {
  objective: "",
  depth: "standard",
  output_format: "technical_report",
  max_sources: "12",
  max_steps: "20",
  max_runtime_seconds: "600",
};

export type FormErrors = Partial<Record<keyof FormValues, string>>;

function parseBound(value: string, min: number, max: number): number | null {
  const parsed = Number(value);
  if (!Number.isInteger(parsed) || parsed < min || parsed > max) return null;
  return parsed;
}

export function validateForm(values: FormValues): { errors: FormErrors; payload?: CreateRunRequest } {
  const errors: FormErrors = {};
  const objective = values.objective.trim();
  if (objective.length < 3 || objective.length > 2000) {
    errors.objective = "Objective must be between 3 and 2000 characters.";
  }

  const maxSources = parseBound(values.max_sources, 1, 100);
  const maxSteps = parseBound(values.max_steps, 1, 100);
  const maxRuntime = parseBound(values.max_runtime_seconds, 10, 3600);
  if (maxSources === null) errors.max_sources = "Use a whole number from 1 to 100.";
  if (maxSteps === null) errors.max_steps = "Use a whole number from 1 to 100.";
  if (maxRuntime === null) errors.max_runtime_seconds = "Use a whole number from 10 to 3600.";

  if (Object.keys(errors).length > 0 || maxSources === null || maxSteps === null || maxRuntime === null) {
    return { errors };
  }

  return {
    errors,
    payload: {
      objective,
      depth: values.depth,
      output_format: values.output_format,
      constraints: {
        max_sources: maxSources,
        max_steps: maxSteps,
        max_runtime_seconds: maxRuntime,
      },
    },
  };
}
