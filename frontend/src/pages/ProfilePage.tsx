import { FormEvent, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useQueryClient } from "@tanstack/react-query";
import { CheckCircle2, Settings, ShieldCheck } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { updateProfile } from "../services/api";

export function ProfilePage() {
  const { user, isLoading } = useAuth();
  const queryClient = useQueryClient();

  const [fullName, setFullName] = useState("");
  const [department, setDepartment] = useState("");
  const [academicYear, setAcademicYear] = useState(2);
  const [semester, setSemester] = useState(3);
  const [preferredLanguage, setPreferredLanguage] = useState<"cpp" | "java" | "python">("cpp");
  const [careerInterest, setCareerInterest] = useState("Software Engineer");
  const [weeklyStudyHours, setWeeklyStudyHours] = useState(10);
  const [visibility, setVisibility] = useState("private");
  const [savedMsg, setSavedMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    if (user?.profile) {
      setFullName(user.profile.full_name);
      setDepartment(user.profile.department ?? "");
      setAcademicYear(user.profile.academic_year ?? 2);
      setSemester(user.profile.semester ?? 3);
      setPreferredLanguage(user.profile.preferred_language);
      setCareerInterest(user.profile.career_interest ?? "");
      setWeeklyStudyHours(user.profile.weekly_study_hours);
      const vis = user.profile.privacy_settings?.profile_visibility;
      if (typeof vis === "string") setVisibility(vis);
    }
  }, [user]);

  if (isLoading) {
    return <p className="font-mono text-xs text-[var(--text-secondary)]">Loading profile...</p>;
  }

  if (!user) {
    return (
      <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
        <h1 className="text-xl font-bold">Profile &amp; Settings</h1>
        <p className="mt-2 text-sm text-[var(--text-secondary)]">
          Sign in to manage your academic profile, study budget, and privacy settings.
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

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setSavedMsg(null);
    setErrorMsg(null);
    try {
      await updateProfile({
        full_name: fullName,
        department: department || null,
        academic_year: academicYear,
        semester,
        preferred_language: preferredLanguage,
        career_interest: careerInterest || null,
        weekly_study_hours: weeklyStudyHours,
        privacy_settings: { profile_visibility: visibility },
      });
      await queryClient.invalidateQueries({ queryKey: ["auth", "me"] });
      setSavedMsg("Profile and study preferences saved.");
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to save profile.");
    }
  };

  return (
    <div className="grid grid-cols-1 gap-8 lg:grid-cols-12">
      <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6 lg:col-span-8">
        <div className="flex items-center gap-2 border-b border-[var(--border-default)] pb-4">
          <Settings className="h-4 w-4 text-[var(--color-accent)]" />
          <h1 className="text-xl font-bold">Student Profile &amp; Preferences</h1>
        </div>

        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          {savedMsg && (
            <div className="flex items-center gap-2 rounded-md border border-[var(--color-success)]/40 bg-[var(--bg-subtle)] p-3 text-xs text-[var(--color-success)]">
              <CheckCircle2 className="h-4 w-4" />
              <span>{savedMsg}</span>
            </div>
          )}
          {errorMsg && (
            <div role="alert" className="rounded-md border border-[var(--color-error)]/40 bg-[var(--bg-subtle)] p-3 text-xs text-[var(--color-error)]">
              {errorMsg}
            </div>
          )}

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label htmlFor="prof-name" className="block text-xs font-medium text-[var(--text-secondary)]">
                Full name
              </label>
              <input
                id="prof-name"
                type="text"
                required
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label htmlFor="prof-dept" className="block text-xs font-medium text-[var(--text-secondary)]">
                Department
              </label>
              <input
                id="prof-dept"
                type="text"
                value={department}
                onChange={(e) => setDepartment(e.target.value)}
                className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div>
              <label htmlFor="prof-year" className="block text-xs font-medium text-[var(--text-secondary)]">
                Academic year
              </label>
              <input
                id="prof-year"
                type="number"
                min={1}
                max={5}
                value={academicYear}
                onChange={(e) => setAcademicYear(Number(e.target.value))}
                className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label htmlFor="prof-sem" className="block text-xs font-medium text-[var(--text-secondary)]">
                Semester
              </label>
              <input
                id="prof-sem"
                type="number"
                min={1}
                max={10}
                value={semester}
                onChange={(e) => setSemester(Number(e.target.value))}
                className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label htmlFor="prof-hours" className="block text-xs font-medium text-[var(--text-secondary)]">
                Weekly study budget (hrs)
              </label>
              <input
                id="prof-hours"
                type="number"
                min={1}
                max={80}
                value={weeklyStudyHours}
                onChange={(e) => setWeeklyStudyHours(Number(e.target.value))}
                className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label htmlFor="prof-lang" className="block text-xs font-medium text-[var(--text-secondary)]">
                Preferred language
              </label>
              <select
                id="prof-lang"
                value={preferredLanguage}
                onChange={(e) =>
                  setPreferredLanguage(e.target.value as "cpp" | "java" | "python")
                }
                className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
              >
                <option value="cpp">C++ (Primary Curriculum)</option>
                <option value="java">Java</option>
                <option value="python">Python</option>
              </select>
            </div>
            <div>
              <label htmlFor="prof-career" className="block text-xs font-medium text-[var(--text-secondary)]">
                Career objective
              </label>
              <input
                id="prof-career"
                type="text"
                value={careerInterest}
                onChange={(e) => setCareerInterest(e.target.value)}
                className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div>
            <label htmlFor="prof-privacy" className="block text-xs font-medium text-[var(--text-secondary)]">
              Profile visibility
            </label>
            <select
              id="prof-privacy"
              value={visibility}
              onChange={(e) => setVisibility(e.target.value)}
              className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
            >
              <option value="private">Private (only you)</option>
              <option value="mentors">Shared with approved mentors</option>
            </select>
          </div>

          <button
            type="submit"
            className="rounded-md bg-[var(--color-primary)] px-4 py-2.5 text-sm font-semibold text-[var(--color-primary-fg)]"
          >
            Save profile
          </button>
        </form>
      </div>

      <aside className="space-y-4 rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6 lg:col-span-4">
        <div className="flex items-center gap-2 border-b border-[var(--border-default)] pb-3">
          <ShieldCheck className="h-4 w-4 text-[var(--color-accent)]" />
          <h2 className="text-sm font-semibold uppercase tracking-wide">Account Security</h2>
        </div>
        <dl className="space-y-2.5 font-mono text-xs">
          <div className="flex justify-between">
            <dt className="text-[var(--text-secondary)]">Email</dt>
            <dd>{user.email}</dd>
          </div>
          <div className="flex justify-between">
            <dt className="text-[var(--text-secondary)]">Role</dt>
            <dd>{user.role}</dd>
          </div>
          <div className="flex justify-between">
            <dt className="text-[var(--text-secondary)]">Email status</dt>
            <dd>{user.email_verified_at ? "Verified" : "Pending"}</dd>
          </div>
          <div className="flex justify-between">
            <dt className="text-[var(--text-secondary)]">Admin MFA</dt>
            <dd>{user.mfa_enabled ? "Enabled" : "Not enrolled"}</dd>
          </div>
        </dl>
      </aside>
    </div>
  );
}
