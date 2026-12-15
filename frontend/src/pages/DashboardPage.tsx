import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import {
  Bar,
  BarChart,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ArrowRight, Flame, ShieldCheck, Target } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { fetchDashboardAnalytics } from "../services/api";

export function DashboardPage() {
  const { user } = useAuth();

  const dashboardQuery = useQuery({
    queryKey: ["analytics", "dashboard"],
    queryFn: fetchDashboardAnalytics,
    enabled: Boolean(user),
  });

  if (!user) {
    return (
      <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
        <h1 className="text-2xl font-bold">Student Analytics Dashboard</h1>
        <p className="mt-2 text-sm text-[var(--text-secondary)]">
          Sign in to view your unified SkillBridge competency, DSA mastery, weekly missions, and
          platform analytics.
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

  if (dashboardQuery.isLoading) {
    return <p className="font-mono text-xs text-[var(--text-secondary)]">Loading dashboard...</p>;
  }

  const data = dashboardQuery.data;
  if (!data) {
    return (
      <p className="text-sm text-[var(--color-error)]">Unable to load dashboard analytics.</p>
    );
  }

  return (
    <div className="space-y-8">
      {/* Welcome & Career Goal Banner */}
      <section className="flex flex-wrap items-end justify-between gap-4 border-b border-[var(--border-default)] pb-6">
        <div>
          <p className="font-mono text-xs uppercase tracking-wider text-[var(--color-accent)]">
            {data.career_goal}
          </p>
          <h1 className="mt-1 text-2xl font-bold sm:text-3xl">
            Welcome back, {data.student_name}
          </h1>
          <p className="mt-1 text-sm text-[var(--text-secondary)]">
            Skill DNA:{" "}
            <span className="font-mono font-semibold text-[var(--text-primary)]">
              {data.overall_skill_dna_score !== null
                ? `${data.overall_skill_dna_score}%`
                : "Not assessed"}
            </span>{" "}
            · Streak:{" "}
            <span className="inline-flex items-center gap-1 font-mono font-semibold text-[var(--color-accent)]">
              <Flame className="h-3.5 w-3.5" />
              {data.weekly_progress.streak_days}d
            </span>
          </p>
        </div>

        {data.recommended_next_topic_id && (
          <Link
            to={`/dsa/topics/${data.recommended_next_topic_id}`}
            className="inline-flex items-center gap-2 rounded-md bg-[var(--color-primary)] px-4 py-2.5 text-xs font-semibold text-[var(--color-primary-fg)]"
          >
            <span>Next: {data.recommended_next_topic_title}</span>
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        )}
      </section>

      {/* Asymmetric 7/5 Split: DSA Stage Mastery Chart + Today's Missions */}
      <section className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5 lg:col-span-7">
          <div className="flex items-center justify-between pb-4">
            <h2 className="text-base font-semibold">DSA Mastery by Stage (Stages 1–15)</h2>
            <Link to="/dsa" className="font-mono text-xs underline">
              Explore all
            </Link>
          </div>
          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data.stage_mastery}>
                <XAxis dataKey="stage_number" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
                <Tooltip />
                <Bar dataKey="mastered_topics" name="Mastered" fill="#0F2942" radius={[3, 3, 0, 0]} />
                <Bar
                  dataKey="learning_or_practicing"
                  name="In Progress"
                  fill="#D95D24"
                  radius={[3, 3, 0, 0]}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="space-y-4 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5 lg:col-span-5">
          <div className="flex items-center justify-between border-b border-[var(--border-default)] pb-3">
            <div className="flex items-center gap-2">
              <Target className="h-4 w-4 text-[var(--color-accent)]" />
              <h2 className="text-base font-semibold">Today&apos;s Missions</h2>
            </div>
            <span className="font-mono text-xs text-[var(--text-secondary)]">
              {data.weekly_progress.completed_minutes} / {data.weekly_progress.weekly_target_minutes}m
              wk
            </span>
          </div>

          {data.today_missions.length === 0 ? (
            <p className="text-xs text-[var(--text-secondary)]">
              No pending missions for today. Visit Daily Missions to review or adjust your schedule.
            </p>
          ) : (
            <ul className="space-y-2">
              {data.today_missions.map((m) => (
                <li
                  key={m.id}
                  className="flex items-center justify-between rounded border border-[var(--border-default)] px-3 py-2 text-xs"
                >
                  <span>{m.title}</span>
                  <span className="font-mono text-[11px] text-[var(--text-secondary)]">
                    {m.status}
                  </span>
                </li>
              ))}
            </ul>
          )}

          <Link to="/missions" className="inline-block font-mono text-xs underline">
            Open Daily Missions
          </Link>
        </div>
      </section>

      {/* 90-Day Coding & Learning Activity Heatmap */}
      <section className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5">
        <div className="flex items-center justify-between pb-3">
          <h2 className="text-base font-semibold">90-Day Activity Heatmap</h2>
          <span className="font-mono text-xs text-[var(--text-secondary)]">
            Persisted mission completions &amp; platform submissions
          </span>
        </div>
        <div className="grid grid-cols-15 gap-1.5 sm:grid-cols-30">
          {data.activity_heatmap.map((cell) => {
            const bg =
              cell.count === 0
                ? "bg-[var(--bg-subtle)]"
                : cell.count <= 2
                  ? "bg-[var(--color-primary)]/40"
                  : cell.count <= 5
                    ? "bg-[var(--color-primary)]/75"
                    : "bg-[var(--color-accent)]";
            return (
              <div
                key={cell.activity_date}
                title={`${cell.activity_date}: ${cell.count} activities`}
                className={`h-3.5 w-full rounded-sm ${bg}`}
              />
            );
          })}
        </div>
      </section>

      {/* Separate Platform Cards + Rating Chart */}
      <section className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3 lg:col-span-7">
          {data.platform_cards.map((card) => (
            <div
              key={card.platform}
              className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-4"
            >
              <p className="font-mono text-xs font-bold">{card.platform}</p>
              <p className="mt-2 font-mono text-xl font-semibold">
                {card.connected ? (card.current_rating ?? "Linked") : "—"}
              </p>
              <p className="mt-1 font-mono text-[11px] text-[var(--text-secondary)]">
                {card.connected
                  ? `${card.problems_solved_count} solved · ${card.verification_method}`
                  : "Not connected"}
              </p>
            </div>
          ))}
        </div>

        <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-4 lg:col-span-5">
          <h2 className="text-sm font-semibold">Rating History</h2>
          {data.rating_series.length === 0 ? (
            <p className="mt-3 text-xs text-[var(--text-secondary)]">
              Connect and sync Codeforces to plot verified rating history.
            </p>
          ) : (
            <div className="mt-2 h-36 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data.rating_series}>
                  <XAxis dataKey="recorded_at" hide />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip />
                  <Line type="monotone" dataKey="rating" stroke="#D95D24" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      </section>

      {/* Skill-Gap Recommendations & Personal Goals */}
      <section className="grid grid-cols-1 gap-8 lg:grid-cols-2">
        <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5">
          <h2 className="text-base font-semibold">Skill-Gap Recommendations</h2>
          {data.skill_gap_recommendations.length === 0 ? (
            <p className="mt-2 text-xs text-[var(--text-secondary)]">
              Complete Skill DNA or sync coding activity to generate targeted recommendations.
            </p>
          ) : (
            <ul className="mt-3 space-y-1.5 font-mono text-xs">
              {data.skill_gap_recommendations.map((rec) => (
                <li
                  key={rec}
                  className="rounded border border-[var(--border-default)] bg-[var(--bg-subtle)] px-3 py-2"
                >
                  {rec}
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5">
          <h2 className="text-base font-semibold">Personal Coding Goals</h2>
          {data.coding_goals.length === 0 ? (
            <p className="mt-2 text-xs text-[var(--text-secondary)]">
              No active goals yet. Add goals in the Competitive Tracker.
            </p>
          ) : (
            <ul className="mt-3 space-y-2 text-xs">
              {data.coding_goals.map((g) => (
                <li
                  key={g.id}
                  className="flex items-center justify-between rounded border border-[var(--border-default)] px-3 py-2"
                >
                  <span>{g.title}</span>
                  <span className="font-mono text-[var(--text-secondary)]">
                    {g.current_value} / {g.target_value}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </div>
      </section>

      {/* Data Source Transparency */}
      <footer className="flex items-start gap-2 rounded-md border border-[var(--border-default)] bg-[var(--bg-subtle)] p-3.5 text-xs text-[var(--text-secondary)]">
        <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-[var(--color-success)]" />
        <span>{data.data_sources_note}</span>
      </footer>
    </div>
  );
}
