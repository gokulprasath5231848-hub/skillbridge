import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { CalendarClock, CheckCircle2, Flame, Target } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import {
  completeDailyMission,
  fetchTodayMissions,
  fetchWeeklyAnalytics,
  rescheduleDailyMission,
} from "../services/api";

export function DailyMissionsPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [feedbackMsg, setFeedbackMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const missionsQuery = useQuery({
    queryKey: ["missions", "today"],
    queryFn: fetchTodayMissions,
    enabled: Boolean(user),
  });

  const weeklyQuery = useQuery({
    queryKey: ["analytics", "weekly"],
    queryFn: fetchWeeklyAnalytics,
    enabled: Boolean(user),
  });

  if (!user) {
    return (
      <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
        <h1 className="text-2xl font-bold">Daily Missions</h1>
        <p className="mt-2 text-sm text-[var(--text-secondary)]">
          Sign in to receive time-budgeted daily lessons, practice problems, and revision tasks.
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

  const handleComplete = async (missionId: string, estMinutes: number) => {
    setErrorMsg(null);
    setFeedbackMsg(null);
    try {
      const updated = await completeDailyMission(missionId, estMinutes);
      setFeedbackMsg(`Completed "${updated.title}". Weekly progress updated.`);
      await queryClient.invalidateQueries({ queryKey: ["missions", "today"] });
      await queryClient.invalidateQueries({ queryKey: ["analytics", "weekly"] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to complete mission.");
    }
  };

  const handleReschedule = async (missionId: string) => {
    setErrorMsg(null);
    setFeedbackMsg(null);
    try {
      const updated = await rescheduleDailyMission(missionId);
      setFeedbackMsg(`Rescheduled "${updated.title}" to tomorrow.`);
      await queryClient.invalidateQueries({ queryKey: ["missions", "today"] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to reschedule mission.");
    }
  };

  const todayData = missionsQuery.data;
  const weekly = weeklyQuery.data;

  return (
    <div className="space-y-8">
      <div className="border-b border-[var(--border-default)] pb-5">
        <p className="font-mono text-xs uppercase tracking-wider text-[var(--color-accent)]">
          Time-Budgeted Daily Plan
        </p>
        <h1 className="mt-1 text-2xl font-bold sm:text-3xl">Daily Missions</h1>
      </div>

      {feedbackMsg && (
        <div className="flex items-center gap-2 rounded-md border border-[var(--color-success)]/40 bg-[var(--bg-surface)] p-3 text-xs text-[var(--color-success)]">
          <CheckCircle2 className="h-4 w-4 shrink-0" />
          <span>{feedbackMsg}</span>
        </div>
      )}
      {errorMsg && (
        <div
          role="alert"
          className="rounded-md border border-[var(--color-error)]/40 bg-[var(--bg-surface)] p-3 text-xs text-[var(--color-error)]"
        >
          {errorMsg}
        </div>
      )}

      {weekly && (
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          <div className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-4">
            <p className="font-mono text-xs text-[var(--text-secondary)]">Daily Budget</p>
            <p className="mt-1 font-mono text-xl font-semibold">
              {todayData?.daily_budget_minutes ?? 0}m
            </p>
          </div>
          <div className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-4">
            <p className="font-mono text-xs text-[var(--text-secondary)]">Weekly Progress</p>
            <p className="mt-1 font-mono text-xl font-semibold">
              {weekly.completed_minutes} / {weekly.weekly_target_minutes}m
            </p>
          </div>
          <div className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-4">
            <p className="font-mono text-xs text-[var(--text-secondary)]">Completion Rate</p>
            <p className="mt-1 font-mono text-xl font-semibold">
              {weekly.completion_rate_percent}%
            </p>
          </div>
          <div className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-4">
            <p className="font-mono text-xs text-[var(--text-secondary)]">Active Streak</p>
            <p className="mt-1 inline-flex items-center gap-1.5 font-mono text-xl font-semibold text-[var(--color-accent)]">
              <Flame className="h-4 w-4" />
              {weekly.streak_days}d
            </p>
          </div>
        </div>
      )}

      {missionsQuery.isLoading ? (
        <p className="font-mono text-xs text-[var(--text-secondary)]">Loading today&apos;s missions...</p>
      ) : missionsQuery.isError ? (
        <p role="alert" className="text-xs text-[var(--color-error)]">
          Unable to load daily missions.
        </p>
      ) : (
        <div className="space-y-3">
          {todayData?.missions.length === 0 ? (
            <p className="text-sm text-[var(--text-secondary)]">
              No pending missions scheduled for today. Adjust your weekly study hours in Profile if
              needed.
            </p>
          ) : (
            todayData?.missions.map((m) => (
              <div
                key={m.id}
                className="flex flex-wrap items-center justify-between gap-4 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-4"
              >
                <div className="flex items-start gap-3">
                  <Target className="mt-0.5 h-4 w-4 text-[var(--color-accent)]" />
                  <div>
                    <span className="font-mono text-[11px] uppercase text-[var(--text-secondary)]">
                      {m.mission_type} · {m.estimated_minutes} min
                    </span>
                    <h2 className="text-sm font-semibold">{m.title}</h2>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  {m.status === "COMPLETED" ? (
                    <span className="inline-flex items-center gap-1 font-mono text-xs text-[var(--color-success)]">
                      <CheckCircle2 className="h-4 w-4" />
                      COMPLETED
                    </span>
                  ) : (
                    <>
                      <button
                        type="button"
                        onClick={() => void handleReschedule(m.id)}
                        className="sb-press inline-flex min-h-[38px] items-center gap-1 rounded-md border border-[var(--border-default)] px-3 py-1.5 text-xs hover:bg-[var(--bg-subtle)]"
                      >
                        <CalendarClock className="h-3.5 w-3.5" />
                        Tomorrow
                      </button>
                      <button
                        type="button"
                        onClick={() => void handleComplete(m.id, m.estimated_minutes)}
                        className="sb-press min-h-[38px] rounded-md bg-[var(--color-primary)] px-3 py-1.5 text-xs font-semibold text-[var(--color-primary-fg)]"
                      >
                        Complete
                      </button>
                    </>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
