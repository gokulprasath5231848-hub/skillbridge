import { TouchEvent, useRef, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import {
  ArrowLeft,
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Lock,
  Unlock,
} from "lucide-react";
import {
  DsaCheckpointResult,
  fetchDsaRevisionQueue,
  fetchDsaTopicDetail,
  fetchDsaTopicLesson,
  markDsaLessonProgress,
  submitDsaCheckpoint,
  submitDsaProblemAttempt,
} from "../services/api";

const LEARNING_FLOW = [
  "UNDERSTAND",
  "VISUALIZE",
  "IMPLEMENT",
  "PRACTISE",
  "ASSESS",
  "REVISE",
] as const;

type FlowStep = (typeof LEARNING_FLOW)[number];

export function DsaTopicDetailPage() {
  const { topicId } = useParams<{ topicId: string }>();
  const queryClient = useQueryClient();
  const [activeStep, setActiveStep] = useState<FlowStep>("UNDERSTAND");
  const [visIdx, setVisIdx] = useState(0);
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [problemNotes, setProblemNotes] = useState<Record<string, string>>({});
  const [checkpointResult, setCheckpointResult] = useState<DsaCheckpointResult | null>(null);
  const [feedbackMsg, setFeedbackMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const touchStart = useRef<{ x: number; y: number } | null>(null);

  const topicQuery = useQuery({
    queryKey: ["dsa", "topic", topicId],
    queryFn: () => fetchDsaTopicDetail(topicId!),
    enabled: Boolean(topicId),
  });

  const lessonQuery = useQuery({
    queryKey: ["dsa", "lesson", topicId],
    queryFn: () => fetchDsaTopicLesson(topicId!),
    enabled: Boolean(topicId),
    retry: false,
  });

  const revisionQuery = useQuery({
    queryKey: ["dsa", "revision"],
    queryFn: fetchDsaRevisionQueue,
    enabled: activeStep === "REVISE",
  });

  if (topicQuery.isLoading) {
    return <p className="font-mono text-xs text-[var(--text-secondary)]">Loading topic...</p>;
  }

  if (topicQuery.isError || !topicQuery.data) {
    return (
      <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
        <p className="text-sm text-[var(--color-error)]">Unable to load DSA topic.</p>
        <Link to="/dsa" className="mt-3 inline-flex items-center gap-1.5 text-xs underline">
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to DSA Mastery
        </Link>
      </div>
    );
  }

  const topic = topicQuery.data;
  const lesson = lessonQuery.data;
  const visSteps = lesson?.visual_config?.steps ?? [];
  const currentVis = visSteps[visIdx];

  const handleMarkLessonRead = async () => {
    if (!lesson) return;
    setErrorMsg(null);
    setFeedbackMsg(null);
    try {
      const res = await markDsaLessonProgress(lesson.id);
      setFeedbackMsg(
        `Progress recorded (${res.mastery_state}). Complete practice + checkpoint to master.`
      );
      await queryClient.invalidateQueries({ queryKey: ["dsa", "topic", topicId] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Unable to update lesson progress.");
    }
  };

  const handleProblemStatus = async (
    problemId: string,
    status: "ATTEMPTED" | "SOLVED" | "NEEDS_REVIEW",
    fallbackNotes: string
  ) => {
    setErrorMsg(null);
    setFeedbackMsg(null);
    try {
      const notes = problemNotes[problemId] ?? fallbackNotes;
      const res = await submitDsaProblemAttempt(problemId, { status, notes });
      setFeedbackMsg(`Problem marked ${res.problem_status} (Topic: ${res.mastery_state}).`);
      await queryClient.invalidateQueries({ queryKey: ["dsa", "lesson", topicId] });
      await queryClient.invalidateQueries({ queryKey: ["dsa", "topic", topicId] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Unable to save problem attempt.");
    }
  };

  const handleSubmitCheckpoint = async () => {
    if (!lesson) return;
    setErrorMsg(null);
    setFeedbackMsg(null);
    const orderedAnswers = lesson.checkpoint_questions.map((q) => answers[q.index] ?? -1);
    if (orderedAnswers.some((a) => a < 0)) {
      setErrorMsg("Select an answer for every checkpoint question first.");
      return;
    }
    try {
      const res = await submitDsaCheckpoint(topic.id, orderedAnswers);
      setCheckpointResult(res);
      setFeedbackMsg(`Checkpoint graded: ${res.score_percent}% (${res.mastery_state}).`);
      await queryClient.invalidateQueries({ queryKey: ["dsa", "topic", topicId] });
      await queryClient.invalidateQueries({ queryKey: ["dsa", "revision"] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to submit checkpoint.");
    }
  };

  const handleTouchStart = (e: TouchEvent<HTMLElement>) => {
    const t = e.touches[0];
    touchStart.current = { x: t.clientX, y: t.clientY };
  };

  const handleTouchEnd = (e: TouchEvent<HTMLElement>) => {
    if (!touchStart.current) return;
    const t = e.changedTouches[0];
    const dx = t.clientX - touchStart.current.x;
    const dy = t.clientY - touchStart.current.y;
    touchStart.current = null;
    if (Math.abs(dx) < 60 || Math.abs(dx) < Math.abs(dy) * 1.5) return;
    const curIdx = LEARNING_FLOW.indexOf(activeStep);
    if (dx < 0 && curIdx < LEARNING_FLOW.length - 1) {
      setActiveStep(LEARNING_FLOW[curIdx + 1]);
    } else if (dx > 0 && curIdx > 0) {
      setActiveStep(LEARNING_FLOW[curIdx - 1]);
    }
  };

  return (
    <div className="space-y-8">
      <div className="border-b border-[var(--border-default)] pb-5">
        <Link
          to="/dsa"
          className="inline-flex items-center gap-1.5 font-mono text-xs text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Curriculum
        </Link>

        <div className="mt-3 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="font-mono text-xs uppercase tracking-wider text-[var(--color-accent)]">
              Stage {topic.stage_number} · {topic.difficulty}
            </p>
            <h1 className="mt-1 text-2xl font-bold sm:text-3xl">{topic.title}</h1>
          </div>

          <div className="flex flex-wrap items-center gap-2 font-mono text-xs">
            <span className="inline-flex items-center gap-1.5 rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] px-3 py-1.5">
              {topic.is_unlocked ? (
                <>
                  <Unlock className="h-3.5 w-3.5 text-[var(--color-success)]" />
                  Unlocked
                </>
              ) : (
                <>
                  <Lock className="h-3.5 w-3.5 text-[var(--text-secondary)]" />
                  Locked
                </>
              )}
            </span>
            <span className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] px-3 py-1.5">
              {topic.availability_status}
            </span>
            <span className="rounded-md bg-[var(--color-primary)] px-3 py-1.5 text-[var(--color-primary-fg)]">
              {topic.mastery_state}
            </span>
          </div>
        </div>
      </div>

      {/* 6-Step Interactive Learning Flow Tabs */}
      <div className="flex flex-wrap gap-2" role="tablist" aria-label="Learning stages">
        {LEARNING_FLOW.map((step, i) => (
          <button
            key={step}
            type="button"
            role="tab"
            aria-selected={activeStep === step}
            onClick={() => setActiveStep(step)}
            className={`sb-press min-h-[38px] rounded-md px-3 py-1.5 font-mono text-xs font-medium ${
              activeStep === step
                ? "bg-[var(--color-primary)] text-[var(--color-primary-fg)]"
                : "border border-[var(--border-default)] bg-[var(--bg-surface)] text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
            }`}
          >
            {i + 1}. {step}
          </button>
        ))}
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

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
        {/* Left 4-col Prerequisites & Dependents */}
        <aside className="space-y-4 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5 lg:col-span-4">
          <h2 className="text-sm font-semibold uppercase tracking-wide">Prerequisites</h2>
          {topic.prerequisites.length === 0 ? (
            <p className="text-xs text-[var(--text-secondary)]">
              Entry-level topic with no prerequisites.
            </p>
          ) : (
            <ul className="space-y-2">
              {topic.prerequisites.map((pre) => (
                <li key={pre.id}>
                  <Link
                    to={`/dsa/topics/${pre.id}`}
                    className="flex items-center justify-between rounded-md border border-[var(--border-default)] px-3 py-2 text-xs hover:border-[var(--color-primary)]"
                  >
                    <span>{pre.title}</span>
                    <span className="font-mono text-[11px] text-[var(--text-secondary)]">
                      {pre.mastery_state}
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          )}

          <h2 className="pt-4 text-sm font-semibold uppercase tracking-wide">Unlocks Next</h2>
          {topic.dependents.length === 0 ? (
            <p className="text-xs text-[var(--text-secondary)]">Terminal topic in this branch.</p>
          ) : (
            <ul className="space-y-2">
              {topic.dependents.map((dep) => (
                <li key={dep.id}>
                  <Link
                    to={`/dsa/topics/${dep.id}`}
                    className="flex items-center justify-between rounded-md border border-[var(--border-default)] px-3 py-2 text-xs hover:border-[var(--color-primary)]"
                  >
                    <span>{dep.title}</span>
                    <span className="font-mono text-[11px] text-[var(--text-secondary)]">
                      {dep.availability_status}
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </aside>

        {/* Right 8-col Active Learning Workspace (supports optional mobile swipe across tabs) */}
        <section
          onTouchStart={handleTouchStart}
          onTouchEnd={handleTouchEnd}
          className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6 lg:col-span-8"
        >
          {lessonQuery.isLoading ? (
            <p className="font-mono text-xs text-[var(--text-secondary)]">Loading lesson...</p>
          ) : !lesson ? (
            <div className="space-y-3">
              <h2 className="text-lg font-semibold">Curriculum Content Staged</h2>
              <p className="text-sm text-[var(--text-secondary)]">
                This topic is currently in{" "}
                <span className="font-mono">{topic.availability_status}</span> state. Full C++
                lessons and checkpoints are authored for core Stage 1–11 topics first.
              </p>
            </div>
          ) : (
            <>
              {activeStep === "UNDERSTAND" && (
                <div className="space-y-5">
                  <div>
                    <h2 className="text-lg font-semibold">{lesson.title}</h2>
                    <p className="mt-2 text-sm text-[var(--text-secondary)]">
                      {lesson.explanation_md}
                    </p>
                  </div>
                  <div className="rounded-md border border-[var(--border-default)] bg-[var(--bg-subtle)] p-4">
                    <p className="font-mono text-xs uppercase text-[var(--color-accent)]">
                      Analogy
                    </p>
                    <p className="mt-1 text-sm">{lesson.analogy_md}</p>
                  </div>
                  <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                    <div>
                      <h3 className="text-xs font-semibold uppercase tracking-wide">Edge Cases</h3>
                      <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-[var(--text-secondary)]">
                        {lesson.edge_cases.map((ec) => (
                          <li key={ec}>{ec}</li>
                        ))}
                      </ul>
                    </div>
                    <div>
                      <h3 className="text-xs font-semibold uppercase tracking-wide">
                        Common Mistakes
                      </h3>
                      <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-[var(--text-secondary)]">
                        {lesson.common_mistakes.map((cm) => (
                          <li key={cm}>{cm}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={() => void handleMarkLessonRead()}
                    className="sb-press min-h-[40px] rounded-md bg-[var(--color-primary)] px-4 py-2 text-xs font-semibold text-[var(--color-primary-fg)]"
                  >
                    Mark Lesson Understood
                  </button>
                </div>
              )}

              {activeStep === "VISUALIZE" && (
                <div className="space-y-4">
                  <h2 className="text-lg font-semibold">Step-by-Step Visual Trace</h2>
                  {currentVis ? (
                    <>
                      <p className="font-mono text-xs text-[var(--color-accent)]">
                        Step {visIdx + 1} / {visSteps.length}: {currentVis.label}
                      </p>
                      <div className="flex flex-wrap gap-2 py-4">
                        {currentVis.array.map((val, i) => (
                          <div
                            key={`${i}-${String(val)}`}
                            className={`flex h-12 min-w-12 items-center justify-center rounded-md border px-3 font-mono text-sm font-semibold transition-colors ${
                              currentVis.active.includes(i)
                                ? "border-[var(--color-accent)] bg-[var(--color-accent)] text-white"
                                : "border-[var(--border-default)] bg-[var(--bg-subtle)]"
                            }`}
                          >
                            {String(val)}
                          </div>
                        ))}
                      </div>
                      <div className="flex items-center gap-2">
                        <button
                          type="button"
                          disabled={visIdx === 0}
                          onClick={() => setVisIdx((v) => Math.max(0, v - 1))}
                          className="sb-press inline-flex min-h-[38px] items-center gap-1 rounded-md border border-[var(--border-default)] px-3 py-1.5 text-xs disabled:opacity-40"
                        >
                          <ChevronLeft className="h-3.5 w-3.5" />
                          Previous
                        </button>
                        <button
                          type="button"
                          disabled={visIdx >= visSteps.length - 1}
                          onClick={() => setVisIdx((v) => Math.min(visSteps.length - 1, v + 1))}
                          className="sb-press inline-flex min-h-[38px] items-center gap-1 rounded-md border border-[var(--border-default)] px-3 py-1.5 text-xs disabled:opacity-40"
                        >
                          Next
                          <ChevronRight className="h-3.5 w-3.5" />
                        </button>
                      </div>
                    </>
                  ) : (
                    <p className="text-xs text-[var(--text-secondary)]">No visual trace steps.</p>
                  )}
                </div>
              )}

              {activeStep === "IMPLEMENT" && (
                <div className="space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <h2 className="text-lg font-semibold">Pseudocode &amp; C++ Reference</h2>
                    <span className="font-mono text-xs text-[var(--text-secondary)]">
                      Time: {lesson.time_complexity} · Space: {lesson.space_complexity}
                    </span>
                  </div>
                  <p className="text-xs text-[var(--text-secondary)]">{lesson.walkthrough_md}</p>
                  <div>
                    <p className="font-mono text-[11px] uppercase text-[var(--text-secondary)]">
                      Pseudocode
                    </p>
                    <pre className="mt-1 overflow-x-auto rounded-md bg-[var(--bg-subtle)] p-3 font-mono text-xs">
                      <code>{lesson.pseudocode}</code>
                    </pre>
                  </div>
                  <div>
                    <p className="font-mono text-[11px] uppercase text-[var(--text-secondary)]">
                      C++ Implementation
                    </p>
                    <pre className="mt-1 overflow-x-auto rounded-md bg-[var(--bg-subtle)] p-4 font-mono text-xs">
                      <code>{lesson.cpp_code}</code>
                    </pre>
                  </div>
                </div>
              )}

              {activeStep === "PRACTISE" && (
                <div className="space-y-4">
                  <h2 className="text-lg font-semibold">Practice Problem Catalogue</h2>
                  <div className="space-y-3">
                    {lesson.problems.map((prob) => (
                      <div
                        key={prob.id}
                        className="space-y-3 rounded-md border border-[var(--border-default)] p-4"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <div>
                            <span className="font-mono text-[11px] text-[var(--color-accent)]">
                              {prob.difficulty} · {prob.pattern}
                            </span>
                            <h3 className="text-sm font-semibold">{prob.title}</h3>
                            <p className="text-xs text-[var(--text-secondary)]">
                              {prob.learning_objective}
                            </p>
                          </div>
                          <div className="flex flex-wrap items-center gap-1.5">
                            {(["ATTEMPTED", "SOLVED", "NEEDS_REVIEW"] as const).map((st) => (
                              <button
                                key={st}
                                type="button"
                                onClick={() =>
                                  void handleProblemStatus(prob.id, st, prob.user_notes)
                                }
                                className={`sb-press min-h-[34px] rounded border px-2.5 py-1 font-mono text-[11px] ${
                                  prob.user_status === st
                                    ? "border-[var(--color-primary)] bg-[var(--color-primary)] text-[var(--color-primary-fg)]"
                                    : "border-[var(--border-default)] hover:bg-[var(--bg-subtle)]"
                                }`}
                              >
                                {st}
                              </button>
                            ))}
                          </div>
                        </div>
                        <div>
                          <label
                            htmlFor={`notes-${prob.id}`}
                            className="sr-only"
                          >
                            Approach notes for {prob.title}
                          </label>
                          <input
                            id={`notes-${prob.id}`}
                            type="text"
                            placeholder="Optional approach notes (saved when status button is clicked)"
                            value={problemNotes[prob.id] ?? prob.user_notes}
                            onChange={(e) =>
                              setProblemNotes((prev) => ({
                                ...prev,
                                [prob.id]: e.target.value,
                              }))
                            }
                            className="w-full rounded border border-[var(--border-default)] bg-[var(--bg-canvas)] px-2.5 py-1.5 text-xs"
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {activeStep === "ASSESS" && (
                <div className="space-y-5">
                  <h2 className="text-lg font-semibold">Knowledge Checkpoint</h2>
                  {lesson.checkpoint_questions.map((q) => (
                    <div
                      key={q.index}
                      className="space-y-2 rounded-md border border-[var(--border-default)] p-4"
                    >
                      <p className="text-sm font-medium">
                        {q.index + 1}. {q.prompt}
                      </p>
                      <div className="space-y-1.5">
                        {q.options.map((opt, optIdx) => (
                          <label
                            key={opt}
                            className="flex cursor-pointer items-center gap-2 rounded px-2 py-1.5 text-xs hover:bg-[var(--bg-subtle)]"
                          >
                            <input
                              type="radio"
                              name={`q-${q.index}`}
                              checked={answers[q.index] === optIdx}
                              onChange={() =>
                                setAnswers((prev) => ({ ...prev, [q.index]: optIdx }))
                              }
                            />
                            <span>{opt}</span>
                          </label>
                        ))}
                      </div>
                    </div>
                  ))}
                  <button
                    type="button"
                    onClick={() => void handleSubmitCheckpoint()}
                    className="sb-press min-h-[40px] rounded-md bg-[var(--color-primary)] px-4 py-2 text-xs font-semibold text-[var(--color-primary-fg)]"
                  >
                    Submit Checkpoint
                  </button>

                  {checkpointResult && (
                    <div className="space-y-2 rounded-md border border-[var(--border-default)] bg-[var(--bg-subtle)] p-4">
                      <p className="font-mono text-sm font-semibold">
                        Score: {checkpointResult.score_percent}% · Mastery:{" "}
                        {checkpointResult.mastery_state}
                      </p>
                      {checkpointResult.results.map((r) => (
                        <p key={r.index} className="text-xs text-[var(--text-secondary)]">
                          Q{r.index + 1}: {r.is_correct ? "Correct" : "Incorrect"} — {r.explanation}
                        </p>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {activeStep === "REVISE" && (
                <div className="space-y-4">
                  <h2 className="text-lg font-semibold">Spaced Revision Queue</h2>
                  <p className="text-sm text-[var(--text-secondary)]">
                    Checkpoints automatically schedule spaced reviews (1d if revision needed, 3d if
                    practicing, 7d if mastered).
                  </p>
                  {revisionQuery.isLoading && (
                    <p className="font-mono text-xs text-[var(--text-secondary)]">
                      Loading revision queue...
                    </p>
                  )}
                  {revisionQuery.data && revisionQuery.data.length === 0 && (
                    <p className="text-xs text-[var(--text-secondary)]">
                      No scheduled revisions yet. Submit a topic checkpoint to populate your queue.
                    </p>
                  )}
                  {revisionQuery.data && revisionQuery.data.length > 0 && (
                    <ul className="space-y-2">
                      {revisionQuery.data.map((item) => (
                        <li key={item.topic_id}>
                          <Link
                            to={`/dsa/topics/${item.topic_id}`}
                            className="flex flex-wrap items-center justify-between gap-2 rounded border border-[var(--border-default)] px-3 py-2 text-xs hover:border-[var(--color-primary)]"
                          >
                            <span className="font-medium">{item.topic_title}</span>
                            <span className="font-mono text-[11px] text-[var(--text-secondary)]">
                              Due {new Date(item.due_at).toLocaleDateString()} · {item.mastery_state}
                            </span>
                          </Link>
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              )}
            </>
          )}
        </section>
      </div>
    </div>
  );
}
