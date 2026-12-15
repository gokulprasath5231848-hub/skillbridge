import { useQuery } from "@tanstack/react-query";
import { Activity, ArrowRight, CheckCircle2, Database, GitBranch, ShieldCheck } from "lucide-react";
import { fetchHealthStatus } from "../services/api";

const LEARNING_STAGES = [
  "01. Assess baseline via Skill DNA",
  "02. Unlock prerequisite topics in the 15-stage DSA DAG",
  "03. Study structured C++ lessons and complexity walkthroughs",
  "04. Complete daily time-budgeted practice and spaced revision",
  "05. Sync verified Codeforces activity alongside portfolio evidence",
];

export function FoundationPage() {
  const { data, isLoading, isError } = useQuery({
    queryKey: ["system-health"],
    queryFn: fetchHealthStatus,
    retry: false,
  });

  return (
    <div className="space-y-12">
      {/* Asymmetric 7/5 Hero Section */}
      <section className="grid grid-cols-1 gap-8 border-b border-[var(--border-default)] pb-10 lg:grid-cols-12 lg:items-start">
        <div className="space-y-5 lg:col-span-7">
          <p className="font-mono text-xs font-medium uppercase tracking-wider text-[var(--color-accent)]">
            Chennai Institute of Technology · Phase 01 Foundation
          </p>
          <h1 className="text-3xl font-bold leading-tight sm:text-4xl lg:text-5xl">
            Structured engineering mastery, measured by evidence.
          </h1>
          <p className="max-w-2xl text-base text-[var(--text-secondary)]">
            CIT SkillBridge connects diagnostic skill assessment, a prerequisite-validated 15-stage
            DSA curriculum, daily study-budget scheduling, and official competitive programming
            tracking into one verifiable workflow.
          </p>
          <div className="flex flex-wrap items-center gap-3 pt-1">
            <span className="inline-flex items-center gap-2 rounded-md bg-[var(--color-primary)] px-4 py-2.5 text-sm font-semibold text-[var(--color-primary-fg)]">
              Phase 01 Active
              <ArrowRight className="h-4 w-4" />
            </span>
            <span className="font-mono text-xs text-[var(--text-secondary)]">
              Learn. Build. Prove. Grow.
            </span>
          </div>
        </div>

        {/* Right Column: Live System Health & Architecture Preview */}
        <aside className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5 lg:col-span-5">
          <div className="flex items-center justify-between border-b border-[var(--border-default)] pb-3">
            <div className="flex items-center gap-2">
              <Activity className="h-4 w-4 text-[var(--color-accent)]" />
              <h2 className="text-sm font-semibold uppercase tracking-wide">
                System Connectivity
              </h2>
            </div>
            <span className="font-mono text-xs text-[var(--text-secondary)]">/api/v1/health</span>
          </div>

          <div className="mt-4 space-y-3 text-sm">
            {isLoading && (
              <p className="font-mono text-xs text-[var(--text-secondary)]">
                Checking backend & PostgreSQL status...
              </p>
            )}
            {isError && (
              <div className="rounded-md border border-[var(--color-warning)]/30 bg-[var(--bg-subtle)] p-3 text-xs text-[var(--text-secondary)]">
                Backend API is offline in standalone preview mode. Start Docker Compose or FastAPI
                on port 8000 to verify live PostgreSQL connectivity.
              </div>
            )}
            {data && (
              <div className="space-y-2 font-mono text-xs">
                <div className="flex items-center justify-between">
                  <span className="text-[var(--text-secondary)]">API Status</span>
                  <span className="inline-flex items-center gap-1.5 text-[var(--color-success)]">
                    <CheckCircle2 className="h-3.5 w-3.5" />
                    {data.status}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-[var(--text-secondary)]">Database</span>
                  <span className="inline-flex items-center gap-1.5 text-[var(--color-success)]">
                    <Database className="h-3.5 w-3.5" />
                    {data.database}
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-[var(--text-secondary)]">Environment</span>
                  <span>{data.environment}</span>
                </div>
              </div>
            )}
          </div>
        </aside>
      </section>

      {/* Purposeful Split: Curriculum Loop + Sample C++ Topic Preview */}
      <section className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        <div className="space-y-4 lg:col-span-5">
          <div className="flex items-center gap-2">
            <GitBranch className="h-4 w-4 text-[var(--color-accent)]" />
            <h2 className="text-xl font-semibold">Continuous Learning Loop</h2>
          </div>
          <p className="text-sm text-[var(--text-secondary)]">
            Every student progresses through a transparent, assessment-backed sequence rather than
            unstructured problem counts.
          </p>
          <ol className="space-y-2.5 pt-2">
            {LEARNING_STAGES.map((stage) => (
              <li
                key={stage}
                className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] px-3.5 py-2.5 font-mono text-xs"
              >
                {stage}
              </li>
            ))}
          </ol>
        </div>

        <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5 lg:col-span-7">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--border-default)] pb-3">
            <div>
              <span className="font-mono text-xs text-[var(--color-accent)]">
                STAGE 02 · SLIDING WINDOW
              </span>
              <h3 className="text-lg font-semibold">Fixed-Size Subarray Sum (C++ Reference)</h3>
            </div>
            <div className="flex items-center gap-2 font-mono text-xs text-[var(--text-secondary)]">
              <ShieldCheck className="h-4 w-4 text-[var(--color-success)]" />
              <span>Time: O(n) · Space: O(1)</span>
            </div>
          </div>

          <pre className="mt-4 overflow-x-auto rounded-md bg-[var(--bg-subtle)] p-4 font-mono text-xs leading-relaxed">
            <code>{`int maxWindowSum(const std::vector<int>& nums, int k) {
    if (k <= 0 || static_cast<int>(nums.size()) < k) return 0;
    int windowSum = 0;
    for (int i = 0; i < k; ++i) windowSum += nums[i];

    int best = windowSum;
    for (int right = k; right < static_cast<int>(nums.size()); ++right) {
        windowSum += nums[right] - nums[right - k];
        if (windowSum > best) best = windowSum;
    }
    return best;
}`}</code>
          </pre>

          <p className="mt-3 text-xs text-[var(--text-secondary)]">
            Prerequisite: <span className="font-mono">Arrays &amp; Prefix Sums</span> · Mastery
            requires checkpoint verification, not lesson views alone.
          </p>
        </div>
      </section>
    </div>
  );
}
