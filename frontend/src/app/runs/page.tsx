import Link from "next/link";

import { RunList } from "@/features/dashboard/RunList";

export default function RunsPage() {
  return (
    <section className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900">Runs</h1>
        <Link
          href="/tasks/new"
          className="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800"
        >
          New research task
        </Link>
      </div>
      <RunList />
    </section>
  );
}
