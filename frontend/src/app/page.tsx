import Link from "next/link";

export default function DashboardPage() {
  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900">Dashboard</h1>
        <p className="mt-2 text-sm text-slate-600">
          Create research objectives, inspect plans and evidence, and review citation-backed reports.
        </p>
      </div>
      <div className="rounded-lg border border-slate-200 bg-white p-6 shadow-sm">
        <h2 className="text-base font-medium text-slate-900">Get started</h2>
        <p className="mt-2 text-sm text-slate-600">
          Research workflows are being built. The application shell and navigation are ready.
        </p>
        <Link
          href="/tasks/new"
          className="mt-4 inline-flex rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-slate-900"
        >
          New research task
        </Link>
      </div>
    </section>
  );
}
