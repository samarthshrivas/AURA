import { TaskCreateForm } from "@/features/task-create/TaskCreateForm";

export default function NewTaskPage() {
  return (
    <section className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900">New research task</h1>
        <p className="mt-2 text-sm text-slate-600">
          Define an objective and bounded budgets. AURA will create a plan and collect evidence.
        </p>
      </div>
      <TaskCreateForm />
    </section>
  );
}
