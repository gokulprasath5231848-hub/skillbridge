import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Activity, AlertTriangle, CheckCircle2, Play } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import {
  AssessmentStart,
  AttemptSubmitResult,
  fetchAssessments,
  fetchMySkillDna,
  startAssessment,
  submitAssessmentAttempt,
} from "../services/api";

export function SkillDnaPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [activeAttempt, setActiveAttempt] = useState<AssessmentStart | null>(null);
  const [selected, setSelected] = useState<Record<string, string>>({});
  const [submitResult, setSubmitResult] = useState<AttemptSubmitResult | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const assessmentsQuery = useQuery({
    queryKey: ["assessments"],
    queryFn: fetchAssessments,
    enabled: Boolean(user),
  });

  const skillDnaQuery = useQuery({
    queryKey: ["skills", "me"],
    queryFn: fetchMySkillDna,
    enabled: Boolean(user),
  });

  if (!user) {
    return (
      <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
        <h1 className="text-2xl font-bold">Skill DNA Diagnostic</h1>
        <p className="mt-2 text-sm text-[var(--text-secondary)]">
          Sign in to take the diagnostic assessment and generate your verified skill profile.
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

  const handleStart = async (assessmentId: string) => {
    setErrorMsg(null);
    setSubmitResult(null);
    setSelected({});
    try {
      const started = await startAssessment(assessmentId);
      setActiveAttempt(started);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Unable to start assessment.");
    }
  };

  const handleSubmit = async () => {
    if (!activeAttempt) return;
    setErrorMsg(null);
    const responses = activeAttempt.questions.map((q) => ({
      question_id: q.id,
      selected_answer: selected[q.id] ?? "",
    }));
    if (responses.some((r) => !r.selected_answer)) {
      setErrorMsg("Please answer all questions before submitting.");
      return;
    }
    try {
      const result = await submitAssessmentAttempt(activeAttempt.attempt_id, responses);
      setSubmitResult(result);
      setActiveAttempt(null);
      await queryClient.invalidateQueries({ queryKey: ["skills", "me"] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Submission failed.");
    }
  };

  const profile = skillDnaQuery.data;

  return (
    <div className="space-y-8">
      <div className="border-b border-[var(--border-default)] pb-5">
        <p className="font-mono text-xs uppercase tracking-wider text-[var(--color-accent)]">
          Diagnostic Skill Engine
        </p>
        <h1 className="mt-1 text-2xl font-bold sm:text-3xl">Skill DNA &amp; Assessments</h1>
      </div>

      {errorMsg && (
        <div
          role="alert"
          className="rounded-md border border-[var(--color-error)]/40 bg-[var(--bg-surface)] p-3 text-xs text-[var(--color-error)]"
        >
          {errorMsg}
        </div>
      )}

      {activeAttempt ? (
        <div className="space-y-6 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[var(--border-default)] pb-4">
            <div>
              <h2 className="text-lg font-semibold">{activeAttempt.title}</h2>
              <p className="font-mono text-xs text-[var(--text-secondary)]">
                {activeAttempt.questions.length} questions · {activeAttempt.time_limit_minutes} min
                target
              </p>
            </div>
            <button
              type="button"
              onClick={() => void handleSubmit()}
              className="rounded-md bg-[var(--color-primary)] px-4 py-2 text-xs font-semibold text-[var(--color-primary-fg)]"
            >
              Submit Assessment
            </button>
          </div>

          <div className="space-y-5">
            {activeAttempt.questions.map((q, idx) => (
              <div key={q.id} className="rounded-md border border-[var(--border-default)] p-4">
                <div className="flex flex-wrap items-center justify-between gap-2 font-mono text-[11px] text-[var(--text-secondary)]">
                  <span className="text-[var(--color-accent)]">
                    Q{idx + 1} · {q.question_type} · {q.skill_name}
                  </span>
                  <span>{q.difficulty}</span>
                </div>
                <p className="mt-2 text-sm font-medium">{q.prompt_markdown}</p>
                {q.code_snippet && (
                  <pre className="mt-2 overflow-x-auto rounded bg-[var(--bg-subtle)] p-3 font-mono text-xs">
                    <code>{q.code_snippet}</code>
                  </pre>
                )}
                <div className="mt-3 space-y-1.5">
                  {q.options.map((opt, optIdx) => (
                    <label
                      key={opt}
                      className="flex cursor-pointer items-center gap-2 rounded px-2 py-1.5 text-xs hover:bg-[var(--bg-subtle)]"
                    >
                      <input
                        type="radio"
                        name={`q-${q.id}`}
                        checked={selected[q.id] === String(optIdx)}
                        onChange={() =>
                          setSelected((prev) => ({ ...prev, [q.id]: String(optIdx) }))
                        }
                      />
                      <span>{opt}</span>
                    </label>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
          {/* Left 5-col: Available Assessments + Recommended Prerequisites */}
          <div className="space-y-6 lg:col-span-5">
            <section className="space-y-3 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5">
              <div className="flex items-center gap-2">
                <Activity className="h-4 w-4 text-[var(--color-accent)]" />
                <h2 className="text-sm font-semibold uppercase tracking-wide">
                  Available Diagnostics
                </h2>
              </div>
              {assessmentsQuery.data?.map((a) => (
                <div
                  key={a.id}
                  className="space-y-2 rounded-md border border-[var(--border-default)] p-4"
                >
                  <h3 className="text-sm font-semibold">{a.title}</h3>
                  <p className="text-xs text-[var(--text-secondary)]">{a.description}</p>
                  <div className="flex items-center justify-between pt-1">
                    <span className="font-mono text-[11px] text-[var(--text-secondary)]">
                      {a.question_count} questions · {a.time_limit_minutes}m
                    </span>
                    <button
                      type="button"
                      onClick={() => void handleStart(a.id)}
                      className="inline-flex items-center gap-1.5 rounded-md bg-[var(--color-primary)] px-3 py-1.5 text-xs font-semibold text-[var(--color-primary-fg)]"
                    >
                      <Play className="h-3 w-3" />
                      Start
                    </button>
                  </div>
                </div>
              ))}
            </section>

            {profile && profile.recommended_prerequisites.length > 0 && (
              <section className="space-y-3 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5">
                <div className="flex items-center gap-2">
                  <AlertTriangle className="h-4 w-4 text-[var(--color-warning)]" />
                  <h2 className="text-sm font-semibold uppercase tracking-wide">
                    Recommended Prerequisites
                  </h2>
                </div>
                <ul className="space-y-1.5 font-mono text-xs">
                  {profile.recommended_prerequisites.map((rec) => (
                    <li
                      key={rec}
                      className="rounded border border-[var(--border-default)] bg-[var(--bg-subtle)] px-3 py-2"
                    >
                      {rec}
                    </li>
                  ))}
                </ul>
              </section>
            )}
          </div>

          {/* Right 7-col: Skill DNA Profile & Recent Result */}
          <div className="space-y-6 lg:col-span-7">
            {submitResult && (
              <section className="space-y-3 rounded-lg border border-[var(--color-success)]/40 bg-[var(--bg-surface)] p-5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <CheckCircle2 className="h-4 w-4 text-[var(--color-success)]" />
                    <h2 className="text-sm font-semibold uppercase tracking-wide">
                      Assessment Result
                    </h2>
                  </div>
                  <span className="font-mono text-lg font-bold">
                    {submitResult.score_percent}% ({submitResult.correct_count}/
                    {submitResult.total_questions})
                  </span>
                </div>
                <div className="space-y-2 pt-2">
                  {submitResult.feedback.map((f, idx) => (
                    <div
                      key={f.question_id}
                      className="rounded border border-[var(--border-default)] p-3 text-xs"
                    >
                      <p className="font-mono font-semibold">
                        Q{idx + 1} ({f.skill_name}):{" "}
                        <span
                          className={
                            f.is_correct
                              ? "text-[var(--color-success)]"
                              : "text-[var(--color-error)]"
                          }
                        >
                          {f.is_correct ? "Correct" : "Incorrect"}
                        </span>
                      </p>
                      <p className="mt-1 text-[var(--text-secondary)]">{f.explanation}</p>
                    </div>
                  ))}
                </div>
              </section>
            )}

            <section className="space-y-4 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5">
              <div className="flex items-center justify-between border-b border-[var(--border-default)] pb-3">
                <h2 className="text-lg font-semibold">Your Skill DNA Profile</h2>
                <span className="font-mono text-sm font-semibold">
                  {profile?.overall_score !== null && profile?.overall_score !== undefined
                    ? `Overall: ${profile.overall_score}%`
                    : "Not yet assessed"}
                </span>
              </div>

              {!profile || profile.skills.length === 0 ? (
                <p className="text-sm text-[var(--text-secondary)]">
                  Complete the diagnostic assessment to map your strong and weak topics.
                </p>
              ) : (
                <div className="space-y-2.5">
                  {profile.skills.map((sk) => (
                    <div
                      key={sk.skill_id}
                      className="flex items-center justify-between rounded-md border border-[var(--border-default)] px-3.5 py-2.5 text-xs"
                    >
                      <div>
                        <span className="font-medium">{sk.name}</span>
                        <span className="ml-2 font-mono text-[11px] text-[var(--text-secondary)]">
                          {sk.category}
                        </span>
                      </div>
                      <div className="flex items-center gap-3 font-mono">
                        <span>{sk.proficiency_score}%</span>
                        <span
                          className={
                            sk.status === "STRONG"
                              ? "text-[var(--color-success)]"
                              : sk.status === "WEAK"
                                ? "text-[var(--color-error)]"
                                : "text-[var(--color-warning)]"
                          }
                        >
                          {sk.status}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </section>
          </div>
        </div>
      )}
    </div>
  );
}
