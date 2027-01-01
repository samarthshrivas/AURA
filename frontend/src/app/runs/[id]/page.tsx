import { Suspense } from "react";
import Link from "next/link";

import { RunDetailView } from "@/features/run-detail/RunDetailView";

export const instant = false;

export default async function RunDetailPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  return (
    <section className="space-y-6">
      <Link href="/runs" className="text-sm font-medium text-slate-600 hover:text-slate-900 hover:underline">
        ← Back to runs
      </Link>
      <Suspense fallback={<p role="status" className="text-sm text-slate-600">Loading run…</p>}>
        <RunDetailView runId={id} />
      </Suspense>
    </section>
  );
}
