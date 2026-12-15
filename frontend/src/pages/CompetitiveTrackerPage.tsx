import { FormEvent, useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { RefreshCw, Terminal, Trash2 } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import {
  connectPlatform,
  createCodingGoal,
  fetchCompetitiveHistory,
  fetchCompetitiveSummary,
  submitPlatformEvidence,
  syncPlatform,
  unlinkPlatform,
} from "../services/api";

export function CompetitiveTrackerPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [handles, setHandles] = useState<Record<string, string>>({});
  const [evidenceTitle, setEvidenceTitle] = useState("");
  const [evidencePlatform, setEvidencePlatform] = useState<"HACKERRANK" | "CODECHEF">("HACKERRANK");
  const [goalPlatform, setGoalPlatform] = useState<
    "CODEFORCES" | "HACKERRANK" | "CODECHEF" | "GENERAL"
  >("CODEFORCES");
  const [goalTitle, setGoalTitle] = useState("");
  const [goalTarget, setGoalTarget] = useState(50);
  const [statusMsg, setStatusMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const summaryQuery = useQuery({
    queryKey: ["competitive", "summary"],
    queryFn: fetchCompetitiveSummary,
    enabled: Boolean(user),
  });

  const historyQuery = useQuery({
    queryKey: ["competitive", "history"],
    queryFn: fetchCompetitiveHistory,
    enabled: Boolean(user),
  });

  if (!user) {
    return (
      <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
        <h1 className="text-2xl font-bold">Competitive Programming Tracker</h1>
        <p className="mt-2 text-sm text-[var(--text-secondary)]">
          Sign in to connect Codeforces (official API), HackerRank, and CodeChef profiles.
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

  const refreshAll = async () => {
    await queryClient.invalidateQueries({ queryKey: ["competitive"] });
  };

  const handleConnect = async (platform: "CODEFORCES" | "HACKERRANK" | "CODECHEF") => {
    setErrorMsg(null);
    setStatusMsg(null);
    const handle = handles[platform]?.trim();
    if (!handle) return;
    try {
      await connectPlatform({ platform, handle });
      setStatusMsg(`${platform} handle connected.`);
      await refreshAll();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Unable to connect handle.");
    }
  };

  const handleSync = async (accountId: string) => {
    setErrorMsg(null);
    setStatusMsg(null);
    try {
      await syncPlatform(accountId);
      setStatusMsg("Codeforces background sync queued.");
      await refreshAll();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Sync failed.");
    }
  };

  const handleUnlink = async (accountId: string) => {
    setErrorMsg(null);
    try {
      await unlinkPlatform(accountId);
      setStatusMsg("Platform account unlinked.");
      await refreshAll();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to unlink account.");
    }
  };

  const handleEvidence = async (e: FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    try {
      await submitPlatformEvidence({
        platform: evidencePlatform,
        title: evidenceTitle,
        category: "BADGE",
      });
      setEvidenceTitle("");
      setStatusMsg("Evidence submitted with PENDING_VERIFICATION status.");
      await refreshAll();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to submit evidence.");
    }
  };

  const handleGoal = async (e: FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);
    try {
      await createCodingGoal({
        platform: goalPlatform,
        title: goalTitle,
        target_value: goalTarget,
      });
      setGoalTitle("");
      setStatusMsg("Coding goal added.");
      await refreshAll();
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to create goal.");
    }
  };

  const summary = summaryQuery.data;
  const history = historyQuery.data;

  return (
    <div className="space-y-8">
      <div className="border-b border-[var(--border-default)] pb-5">
        <p className="font-mono text-xs uppercase tracking-wider text-[var(--color-accent)]">
          Separate Verified Platform Metrics
        </p>
        <h1 className="mt-1 text-2xl font-bold sm:text-3xl">Competitive Programming Tracker</h1>
      </div>

      {statusMsg && (
        <div className="rounded-md border border-[var(--color-success)]/40 bg-[var(--bg-surface)] p-3 text-xs text-[var(--color-success)]">
          {statusMsg}
        </div>
      )}
      {errorMsg && (
        <div role="alert" className="rounded-md border border-[var(--color-error)]/40 bg-[var(--bg-surface)] p-3 text-xs text-[var(--color-error)]">
          {errorMsg}
        </div>
      )}

      {/* Three Separate Platform Cards */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {summary?.platform_cards.map((card) => (
          <section
            key={card.platform}
            className="flex flex-col justify-between rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5"
          >
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Terminal className="h-4 w-4 text-[var(--color-accent)]" />
                  <h2 className="font-mono text-sm font-bold">{card.platform}</h2>
                </div>
                <span className="font-mono text-[11px] text-[var(--text-secondary)]">
                  {card.verification_method ?? "NOT LINKED"}
                </span>
              </div>

              {card.connected ? (
                <div className="space-y-2 text-xs">
                  <p className="font-mono">
                    Handle:{" "}
                    <a
                      href={card.profile_url ?? "#"}
                      target="_blank"
                      rel="noreferrer"
                      className="underline"
                    >
                      {card.handle}
                    </a>
                  </p>
                  <div className="grid grid-cols-2 gap-2 pt-1 font-mono">
                    <div className="rounded bg-[var(--bg-subtle)] p-2.5">
                      <span className="block text-[10px] text-[var(--text-secondary)]">Rating</span>
                      <span className="text-sm font-semibold">
                        {card.current_rating ?? "—"}
                      </span>
                    </div>
                    <div className="rounded bg-[var(--bg-subtle)] p-2.5">
                      <span className="block text-[10px] text-[var(--text-secondary)]">Solved</span>
                      <span className="text-sm font-semibold">{card.problems_solved_count}</span>
                    </div>
                  </div>
                  <p className="font-mono text-[11px] text-[var(--text-secondary)]">
                    Sync: {card.sync_status}
                  </p>
                </div>
              ) : (
                <div className="flex gap-2 pt-2">
                  <input
                    type="text"
                    placeholder={`${card.platform.toLowerCase()} handle`}
                    value={handles[card.platform] ?? ""}
                    onChange={(e) =>
                      setHandles((prev) => ({ ...prev, [card.platform]: e.target.value }))
                    }
                    className="min-w-0 flex-1 rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-2.5 py-1.5 font-mono text-xs"
                  />
                  <button
                    type="button"
                    onClick={() => void handleConnect(card.platform)}
                    className="rounded-md bg-[var(--color-primary)] px-3 py-1.5 text-xs font-semibold text-[var(--color-primary-fg)]"
                  >
                    Link
                  </button>
                </div>
              )}
            </div>

            {card.connected && card.account_id && (
              <div className="mt-4 flex items-center justify-between border-t border-[var(--border-default)] pt-3">
                {card.platform === "CODEFORCES" ? (
                  <button
                    type="button"
                    onClick={() => void handleSync(card.account_id!)}
                    className="inline-flex items-center gap-1.5 rounded border border-[var(--border-default)] px-2.5 py-1 text-xs hover:bg-[var(--bg-subtle)]"
                  >
                    <RefreshCw className="h-3 w-3" />
                    Sync API
                  </button>
                ) : (
                  <span className="font-mono text-[11px] text-[var(--text-secondary)]">
                    Evidence-based
                  </span>
                )}
                <button
                  type="button"
                  onClick={() => void handleUnlink(card.account_id!)}
                  aria-label={`Unlink ${card.platform}`}
                  className="text-[var(--text-secondary)] hover:text-[var(--color-error)]"
                >
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
            )}
          </section>
        ))}
      </div>

      {/* Asymmetric Split: Coding Intelligence + Evidence/Goals */}
      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        <section className="space-y-4 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5 lg:col-span-7">
          <h2 className="text-lg font-semibold">Coding Intelligence &amp; Contest History</h2>
          {summary && (
            <p className="text-xs text-[var(--text-secondary)]">
              {summary.intelligence.disclaimer}
            </p>
          )}
          <div className="space-y-2">
            {summary?.intelligence.frequently_practiced.map((sig) => (
              <div
                key={sig.tag}
                className="flex items-center justify-between rounded border border-[var(--border-default)] px-3 py-2 font-mono text-xs"
              >
                <span>{sig.tag}</span>
                <span>
                  {sig.accepted_count}/{sig.total_attempts} AC ({sig.acceptance_rate_percent}%)
                </span>
              </div>
            ))}
          </div>

          {history && history.contests.length > 0 && (
            <div className="overflow-x-auto pt-2">
              <table className="w-full text-left font-mono text-xs">
                <thead>
                  <tr className="border-b border-[var(--border-default)] text-[var(--text-secondary)]">
                    <th className="py-2">Contest</th>
                    <th className="py-2">Rank</th>
                    <th className="py-2">Rating</th>
                  </tr>
                </thead>
                <tbody>
                  {history.contests.slice(0, 8).map((c) => (
                    <tr key={`${c.platform}-${c.contest_name}`} className="border-b border-[var(--border-default)]/50">
                      <td className="py-2 pr-3">{c.contest_name}</td>
                      <td className="py-2 pr-3">{c.rank ?? "—"}</td>
                      <td className="py-2">{c.new_rating ?? "—"}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        <div className="space-y-6 lg:col-span-5">
          <form
            onSubmit={handleEvidence}
            className="space-y-3 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5"
          >
            <h2 className="text-sm font-semibold uppercase tracking-wide">
              Log HackerRank / CodeChef Evidence
            </h2>
            <select
              aria-label="Evidence platform"
              value={evidencePlatform}
              onChange={(e) => setEvidencePlatform(e.target.value as "HACKERRANK" | "CODECHEF")}
              className="w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-xs"
            >
              <option value="HACKERRANK">HackerRank</option>
              <option value="CODECHEF">CodeChef</option>
            </select>
            <input
              type="text"
              required
              placeholder="e.g. 5-Star C++ Badge or 3-Star CodeChef"
              value={evidenceTitle}
              onChange={(e) => setEvidenceTitle(e.target.value)}
              className="w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-xs"
            />
            <button
              type="submit"
              className="rounded-md bg-[var(--color-primary)] px-3 py-2 text-xs font-semibold text-[var(--color-primary-fg)]"
            >
              Submit Evidence
            </button>
          </form>

          <form
            onSubmit={handleGoal}
            className="space-y-3 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5"
          >
            <h2 className="text-sm font-semibold uppercase tracking-wide">Personal Coding Goal</h2>
            <select
              aria-label="Goal platform"
              value={goalPlatform}
              onChange={(e) =>
                setGoalPlatform(
                  e.target.value as "CODEFORCES" | "HACKERRANK" | "CODECHEF" | "GENERAL"
                )
              }
              className="w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-xs"
            >
              <option value="CODEFORCES">Codeforces</option>
              <option value="HACKERRANK">HackerRank</option>
              <option value="CODECHEF">CodeChef</option>
              <option value="GENERAL">General</option>
            </select>
            <div className="flex gap-2">
              <input
                type="text"
                required
                placeholder="e.g. Reach 1200 Codeforces rating"
                value={goalTitle}
                onChange={(e) => setGoalTitle(e.target.value)}
                className="min-w-0 flex-1 rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-xs"
              />
              <input
                type="number"
                min={1}
                value={goalTarget}
                onChange={(e) => setGoalTarget(Number(e.target.value))}
                className="w-20 rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-2 py-2 font-mono text-xs"
              />
            </div>
            <button
              type="submit"
              className="sb-press rounded-md border border-[var(--border-default)] px-3 py-1.5 text-xs font-medium hover:border-[var(--color-primary)]"
            >
              Add Goal
            </button>
          </form>

          {summary && summary.goals.length > 0 && (
            <div className="space-y-2 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5">
              <h3 className="text-xs font-semibold uppercase tracking-wide">Active Goals</h3>
              {summary.goals.map((g) => (
                <div
                  key={g.id}
                  className="flex items-center justify-between rounded border border-[var(--border-default)] px-3 py-2 font-mono text-xs"
                >
                  <span>
                    [{g.platform}] {g.title}
                  </span>
                  <span className="text-[var(--text-secondary)]">
                    {g.current_value}/{g.target_value}
                  </span>
                </div>
              ))}
            </div>
          )}

          {summary && summary.achievements.length > 0 && (
            <div className="space-y-2 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5">
              <h3 className="text-xs font-semibold uppercase tracking-wide">
                Submitted Evidence
              </h3>
              {summary.achievements.map((a) => (
                <div
                  key={a.id}
                  className="flex items-center justify-between rounded border border-[var(--border-default)] px-3 py-2 text-xs"
                >
                  <span>
                    {a.platform}: {a.title}
                  </span>
                  <span className="font-mono text-[10px] text-[var(--text-secondary)]">
                    {a.verification_status}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
