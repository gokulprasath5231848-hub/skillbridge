import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { GitBranch, Layers, Lock, Search, Unlock } from "lucide-react";
import { DsaDagGraph } from "../components/DsaDagGraph";
import { useAuth } from "../hooks/useAuth";
import {
  fetchDsaCategories,
  fetchDsaProgress,
  fetchDsaRoadmap,
  fetchDsaTopics,
} from "../services/api";

const STATUS_BADGE: Record<string, string> = {
  AVAILABLE: "border-[var(--color-success)]/40 text-[var(--color-success)]",
  REVIEWED: "border-[var(--color-success)]/40 text-[var(--color-success)]",
  DRAFT: "border-[var(--color-warning)]/40 text-[var(--color-warning)]",
  PLANNED: "border-[var(--border-default)] text-[var(--text-secondary)]",
};

export function DsaExplorerPage() {
  const { user } = useAuth();
  const [selectedCategoryId, setSelectedCategoryId] = useState<string>("");
  const [statusFilter, setStatusFilter] = useState<string>("");
  const [search, setSearch] = useState<string>("");
  const [viewMode, setViewMode] = useState<"explorer" | "graph">("explorer");
  const [graphSubMode, setGraphSubMode] = useState<"canvas" | "stages">("canvas");

  const categoriesQuery = useQuery({
    queryKey: ["dsa", "categories"],
    queryFn: fetchDsaCategories,
    enabled: Boolean(user),
  });

  const topicsQuery = useQuery({
    queryKey: ["dsa", "topics", selectedCategoryId, statusFilter, search],
    queryFn: () =>
      fetchDsaTopics({
        category_id: selectedCategoryId || undefined,
        availability_status: statusFilter || undefined,
        search: search || undefined,
      }),
    enabled: Boolean(user),
  });

  const progressQuery = useQuery({
    queryKey: ["dsa", "progress"],
    queryFn: fetchDsaProgress,
    enabled: Boolean(user),
  });

  const roadmapQuery = useQuery({
    queryKey: ["dsa", "roadmap"],
    queryFn: fetchDsaRoadmap,
    enabled: Boolean(user) && viewMode === "graph",
  });

  const roadmapByStage = useMemo(() => {
    const grouped = new Map<number, NonNullable<typeof roadmapQuery.data>["nodes"]>();
    if (!roadmapQuery.data) return grouped;
    for (const node of roadmapQuery.data.nodes) {
      const list = grouped.get(node.stage_number) ?? [];
      list.push(node);
      grouped.set(node.stage_number, list);
    }
    return grouped;
  }, [roadmapQuery.data]);

  if (!user) {
    return (
      <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
        <h1 className="text-2xl font-bold">DSA Mastery Curriculum</h1>
        <p className="mt-2 text-sm text-[var(--text-secondary)]">
          Sign in to explore all 15 curriculum stages, prerequisite DAG connections, and mastery
          tracking.
        </p>
        <Link
          to="/login"
          className="mt-4 inline-block rounded-md bg-[var(--color-primary)] px-4 py-2 text-sm font-semibold text-[var(--color-primary-fg)]"
        >
          Sign in
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-[var(--border-default)] pb-5">
        <div>
          <p className="font-mono text-xs uppercase tracking-wider text-[var(--color-accent)]">
            15-Stage Structured Curriculum
          </p>
          <h1 className="mt-1 text-2xl font-bold sm:text-3xl">DSA Mastery</h1>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setViewMode("explorer")}
            className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium ${
              viewMode === "explorer"
                ? "bg-[var(--color-primary)] text-[var(--color-primary-fg)]"
                : "border border-[var(--border-default)] bg-[var(--bg-surface)] text-[var(--text-secondary)]"
            }`}
          >
            <Layers className="h-3.5 w-3.5" />
            Topic Explorer
          </button>
          <button
            type="button"
            onClick={() => setViewMode("graph")}
            className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium ${
              viewMode === "graph"
                ? "bg-[var(--color-primary)] text-[var(--color-primary-fg)]"
                : "border border-[var(--border-default)] bg-[var(--bg-surface)] text-[var(--text-secondary)]"
            }`}
          >
            <GitBranch className="h-3.5 w-3.5" />
            Prerequisite DAG
          </button>
        </div>
      </div>

      {progressQuery.data && (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-3.5">
            <p className="font-mono text-xs text-[var(--text-secondary)]">Total Topics</p>
            <p className="mt-1 font-mono text-xl font-semibold">
              {progressQuery.data.total_topics}
            </p>
          </div>
          <div className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-3.5">
            <p className="font-mono text-xs text-[var(--text-secondary)]">Available Lessons</p>
            <p className="mt-1 font-mono text-xl font-semibold">
              {progressQuery.data.available_topics}
            </p>
          </div>
          <div className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-3.5">
            <p className="font-mono text-xs text-[var(--text-secondary)]">Mastered</p>
            <p className="mt-1 font-mono text-xl font-semibold text-[var(--color-success)]">
              {progressQuery.data.mastered_count}
            </p>
          </div>
          <div className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-3.5">
            <p className="font-mono text-xs text-[var(--text-secondary)]">Needs Revision</p>
            <p className="mt-1 font-mono text-xl font-semibold text-[var(--color-warning)]">
              {progressQuery.data.needs_revision_count}
            </p>
          </div>
        </div>
      )}

      {viewMode === "explorer" ? (
        <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
          {/* Left 4-col Stage Navigation */}
          <aside className="space-y-2 lg:col-span-4">
            <button
              type="button"
              onClick={() => setSelectedCategoryId("")}
              className={`w-full rounded-md border px-3.5 py-2.5 text-left text-xs font-medium transition-colors ${
                selectedCategoryId === ""
                  ? "border-[var(--color-primary)] bg-[var(--color-primary)] text-[var(--color-primary-fg)]"
                  : "border-[var(--border-default)] bg-[var(--bg-surface)] hover:bg-[var(--bg-subtle)]"
              }`}
            >
              All 15 Stages
            </button>
            {categoriesQuery.data?.map((cat) => (
              <button
                key={cat.id}
                type="button"
                onClick={() => setSelectedCategoryId(cat.id)}
                className={`w-full rounded-md border px-3.5 py-2.5 text-left transition-colors ${
                  selectedCategoryId === cat.id
                    ? "border-[var(--color-primary)] bg-[var(--color-primary)] text-[var(--color-primary-fg)]"
                    : "border-[var(--border-default)] bg-[var(--bg-surface)] hover:bg-[var(--bg-subtle)]"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-semibold">{cat.title}</span>
                  <span className="font-mono text-[11px] opacity-80">{cat.topic_count}</span>
                </div>
              </button>
            ))}
          </aside>

          {/* Right 8-col Topic List */}
          <div className="space-y-4 lg:col-span-8">
            <div className="flex flex-col gap-3 sm:flex-row">
              <div className="relative flex-1">
                <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-[var(--text-secondary)]" />
                <input
                  type="search"
                  placeholder="Search DSA topics..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  className="w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] py-2 pl-9 pr-3 text-sm"
                />
              </div>
              <select
                aria-label="Filter by availability"
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
                className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] px-3 py-2 text-sm"
              >
                <option value="">All states</option>
                <option value="AVAILABLE">Available</option>
                <option value="REVIEWED">Reviewed</option>
                <option value="DRAFT">Draft</option>
                <option value="PLANNED">Planned</option>
              </select>
            </div>

            {topicsQuery.isLoading && (
              <p className="font-mono text-xs text-[var(--text-secondary)]">Loading topics...</p>
            )}
            {topicsQuery.isError && (
              <p role="alert" className="text-xs text-[var(--color-error)]">
                Unable to load topics. Please try again.
              </p>
            )}
            {!topicsQuery.isLoading && topicsQuery.data?.length === 0 && (
              <p className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-4 text-xs text-[var(--text-secondary)]">
                No topics match your current filter.
              </p>
            )}

            <div className="space-y-2.5">
              {topicsQuery.data?.map((topic) => (
                <Link
                  key={topic.id}
                  to={`/dsa/topics/${topic.id}`}
                  className="block rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-4 transition-colors hover:border-[var(--color-primary)]"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2.5">
                      {topic.is_unlocked ? (
                        <Unlock className="h-4 w-4 text-[var(--color-success)]" />
                      ) : (
                        <Lock className="h-4 w-4 text-[var(--text-secondary)]" />
                      )}
                      <span className="font-medium">{topic.title}</span>
                    </div>
                    <div className="flex items-center gap-2 font-mono text-[11px]">
                      <span className="rounded border border-[var(--border-default)] px-2 py-0.5">
                        Stage {topic.stage_number}
                      </span>
                      <span
                        className={`rounded border px-2 py-0.5 ${
                          STATUS_BADGE[topic.availability_status] ?? ""
                        }`}
                      >
                        {topic.availability_status}
                      </span>
                      <span className="text-[var(--text-secondary)]">{topic.mastery_state}</span>
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        </div>
      ) : (
        <div className="space-y-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <p className="text-sm text-[var(--text-secondary)]">
              Directed Acyclic Graph (DAG) stage progression. Topics unlock automatically once all
              prerequisite topics reach <span className="font-mono">MASTERED</span>.
            </p>
            <div className="flex items-center gap-1.5">
              <button
                type="button"
                onClick={() => setGraphSubMode("canvas")}
                className={`sb-press rounded-md px-3 py-1.5 text-xs font-medium ${
                  graphSubMode === "canvas"
                    ? "bg-[var(--color-primary)] text-[var(--color-primary-fg)]"
                    : "border border-[var(--border-default)] bg-[var(--bg-surface)]"
                }`}
              >
                Interactive Canvas
              </button>
              <button
                type="button"
                onClick={() => setGraphSubMode("stages")}
                className={`sb-press rounded-md px-3 py-1.5 text-xs font-medium ${
                  graphSubMode === "stages"
                    ? "bg-[var(--color-primary)] text-[var(--color-primary-fg)]"
                    : "border border-[var(--border-default)] bg-[var(--bg-surface)]"
                }`}
              >
                Stage List
              </button>
            </div>
          </div>

          {roadmapQuery.isLoading && (
            <p className="font-mono text-xs text-[var(--text-secondary)]">Loading DAG...</p>
          )}
          {roadmapQuery.isError && (
            <p role="alert" className="text-xs text-[var(--color-error)]">
              Unable to load prerequisite roadmap.
            </p>
          )}

          {roadmapQuery.data && graphSubMode === "canvas" && (
            <DsaDagGraph roadmap={roadmapQuery.data} />
          )}

          {roadmapQuery.data &&
            graphSubMode === "stages" &&
            Array.from(roadmapByStage.entries())
              .sort(([a], [b]) => a - b)
              .map(([stage, nodes]) => (
                <div
                  key={stage}
                  className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-4"
                >
                  <h2 className="font-mono text-xs font-semibold uppercase tracking-wider text-[var(--color-accent)]">
                    Stage {stage}
                  </h2>
                  <div className="mt-3 flex flex-wrap gap-2">
                    {nodes.map((node) => (
                      <Link
                        key={node.id}
                        to={`/dsa/topics/${node.id}`}
                        className={`sb-press inline-flex items-center gap-1.5 rounded-md border px-3 py-1.5 text-xs font-medium ${
                          node.is_unlocked
                            ? "border-[var(--color-primary)]/40 bg-[var(--bg-subtle)]"
                            : "border-[var(--border-default)] opacity-70"
                        }`}
                      >
                        {node.is_unlocked ? (
                          <Unlock className="h-3 w-3 text-[var(--color-success)]" />
                        ) : (
                          <Lock className="h-3 w-3" />
                        )}
                        {node.title}
                      </Link>
                    ))}
                  </div>
                </div>
              ))}
        </div>
      )}
    </div>
  );
}
