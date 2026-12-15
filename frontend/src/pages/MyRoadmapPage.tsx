import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCircle2, Compass, Lock, Unlock } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import {
  enrollCareerTrack,
  fetchCareerTracks,
  fetchMyRoadmap,
} from "../services/api";

export function MyRoadmapPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const tracksQuery = useQuery({
    queryKey: ["roadmaps", "tracks"],
    queryFn: fetchCareerTracks,
    enabled: Boolean(user),
  });

  const roadmapQuery = useQuery({
    queryKey: ["roadmaps", "me"],
    queryFn: fetchMyRoadmap,
    enabled: Boolean(user),
  });

  if (!user) {
    return (
      <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
        <h1 className="text-2xl font-bold">My Personalized Roadmap</h1>
        <p className="mt-2 text-sm text-[var(--text-secondary)]">
          Sign in to generate your prerequisite-ordered career roadmap.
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

  const handleEnroll = async (slug: string) => {
    setErrorMsg(null);
    try {
      await enrollCareerTrack(slug);
      await queryClient.invalidateQueries({ queryKey: ["roadmaps", "me"] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Unable to switch career track.");
    }
  };

  const roadmap = roadmapQuery.data;

  return (
    <div className="space-y-8">
      <div className="flex flex-wrap items-end justify-between gap-4 border-b border-[var(--border-default)] pb-5">
        <div>
          <p className="font-mono text-xs uppercase tracking-wider text-[var(--color-accent)]">
            Topological Learning Sequence
          </p>
          <h1 className="mt-1 text-2xl font-bold sm:text-3xl">My Roadmap</h1>
        </div>

        {roadmap && (
          <div className="font-mono text-xs text-[var(--text-secondary)]">
            Track: <span className="font-semibold text-[var(--text-primary)]">{roadmap.track_title}</span>{" "}
            · {roadmap.completed_items} / {roadmap.total_items} Mastered
          </div>
        )}
      </div>

      {errorMsg && (
        <div role="alert" className="rounded-md border border-[var(--color-error)]/40 bg-[var(--bg-surface)] p-3 text-xs text-[var(--color-error)]">
          {errorMsg}
        </div>
      )}
      {roadmapQuery.isLoading && (
        <p className="font-mono text-xs text-[var(--text-secondary)]">Generating roadmap...</p>
      )}
      {roadmapQuery.isError && (
        <p role="alert" className="text-xs text-[var(--color-error)]">Unable to load roadmap.</p>
      )}

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        {/* Left 4-col Career Track Selector */}
        <aside className="space-y-3 lg:col-span-4">
          <div className="flex items-center gap-2">
            <Compass className="h-4 w-4 text-[var(--color-accent)]" />
            <h2 className="text-sm font-semibold uppercase tracking-wide">Career Tracks</h2>
          </div>
          {tracksQuery.data?.map((track) => {
            const isCurrent = roadmap?.track_slug === track.slug;
            return (
              <div
                key={track.id}
                className={`rounded-md border p-4 ${
                  isCurrent
                    ? "border-[var(--color-primary)] bg-[var(--bg-surface)]"
                    : "border-[var(--border-default)] bg-[var(--bg-surface)]"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <h3 className="text-sm font-semibold">{track.title}</h3>
                  <span className="font-mono text-[11px] text-[var(--text-secondary)]">
                    {track.suggested_hours_per_week}h/wk
                  </span>
                </div>
                <p className="mt-1 text-xs text-[var(--text-secondary)]">{track.description}</p>
                <div className="mt-3">
                  {isCurrent ? (
                    <span className="font-mono text-[11px] text-[var(--color-success)]">
                      Active Track
                    </span>
                  ) : track.is_active ? (
                    <button
                      type="button"
                      onClick={() => void handleEnroll(track.slug)}
                      className="rounded border border-[var(--border-default)] px-2.5 py-1 text-xs font-medium hover:border-[var(--color-primary)]"
                    >
                      Switch to track
                    </button>
                  ) : (
                    <span className="font-mono text-[11px] text-[var(--text-secondary)]">
                      PLANNED
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </aside>

        {/* Right 8-col Ordered Sequence */}
        <section className="space-y-4 lg:col-span-8">
          {roadmap?.recommended_next && (
            <div className="rounded-lg border border-[var(--color-accent)]/50 bg-[var(--bg-surface)] p-4">
              <p className="font-mono text-[11px] uppercase text-[var(--color-accent)]">
                Recommended Next Topic
              </p>
              <div className="mt-1 flex flex-wrap items-center justify-between gap-2">
                <span className="text-base font-semibold">
                  {roadmap.recommended_next.topic_title}
                </span>
                <Link
                  to={`/dsa/topics/${roadmap.recommended_next.dsa_topic_id}`}
                  className="rounded-md bg-[var(--color-primary)] px-3 py-1.5 text-xs font-semibold text-[var(--color-primary-fg)]"
                >
                  Open Lesson
                </Link>
              </div>
            </div>
          )}

          <div className="space-y-2">
            {roadmap?.items.map((item) => (
              <Link
                key={item.id}
                to={`/dsa/topics/${item.dsa_topic_id}`}
                className="flex flex-wrap items-center justify-between gap-2 rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] px-4 py-3 text-sm hover:border-[var(--color-primary)]"
              >
                <div className="flex items-center gap-3">
                  <span className="font-mono text-xs text-[var(--text-secondary)]">
                    {String(item.sequence_order).padStart(2, "0")}
                  </span>
                  {item.status === "COMPLETED" ? (
                    <CheckCircle2 className="h-4 w-4 text-[var(--color-success)]" />
                  ) : item.status === "UNLOCKED" ? (
                    <Unlock className="h-4 w-4 text-[var(--color-accent)]" />
                  ) : (
                    <Lock className="h-4 w-4 text-[var(--text-secondary)]" />
                  )}
                  <span className="font-medium">{item.topic_title}</span>
                  {item.is_weak_skill_gap && (
                    <span className="rounded border border-[var(--color-warning)]/40 px-2 py-0.5 font-mono text-[10px] text-[var(--color-warning)]">
                      SKILL GAP
                    </span>
                  )}
                </div>
                <span className="font-mono text-xs text-[var(--text-secondary)]">
                  Stage {item.stage_number} · {item.status}
                </span>
              </Link>
            ))}
          </div>
        </section>
      </div>
    </div>
  );
}
