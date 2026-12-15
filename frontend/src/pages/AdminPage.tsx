import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { Database, ShieldAlert, Users } from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import {
  fetchAdminAuditEvents,
  fetchAdminCohortAnalytics,
  fetchAdminUsers,
  triggerAdminSeed,
  updateAdminUserRole,
  updateAdminUserStatus,
} from "../services/api";

type AdminTab = "cohort" | "users" | "curriculum" | "audit";

export function AdminPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [tab, setTab] = useState<AdminTab>("cohort");
  const [actionMsg, setActionMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const isVerifiedAdmin = Boolean(user && user.role === "ADMIN" && user.mfa_verified);

  const cohortQuery = useQuery({
    queryKey: ["admin", "cohort"],
    queryFn: fetchAdminCohortAnalytics,
    enabled: isVerifiedAdmin && tab === "cohort",
  });

  const usersQuery = useQuery({
    queryKey: ["admin", "users"],
    queryFn: fetchAdminUsers,
    enabled: isVerifiedAdmin && tab === "users",
  });

  const auditQuery = useQuery({
    queryKey: ["admin", "audit"],
    queryFn: fetchAdminAuditEvents,
    enabled: isVerifiedAdmin && tab === "audit",
  });

  if (!user || user.role !== "ADMIN") {
    return (
      <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
        <div className="flex items-center gap-2 text-[var(--color-error)]">
          <ShieldAlert className="h-4 w-4" />
          <h1 className="text-xl font-bold">Administrator Access Required</h1>
        </div>
        <p className="mt-2 text-sm text-[var(--text-secondary)]">
          This area is restricted to verified administrators with MFA enabled.
        </p>
      </div>
    );
  }

  if (!user.mfa_verified) {
    return (
      <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
        <h1 className="text-xl font-bold">MFA Verification Required</h1>
        <p className="mt-2 text-sm text-[var(--text-secondary)]">
          Complete TOTP verification before accessing administrative controls.
        </p>
        <Link
          to="/mfa-verify"
          className="mt-4 inline-block rounded-md bg-[var(--color-primary)] px-4 py-2 text-xs font-semibold text-[var(--color-primary-fg)]"
        >
          Verify MFA
        </Link>
      </div>
    );
  }

  const handleSeed = async () => {
    setErrorMsg(null);
    setActionMsg(null);
    try {
      const res = await triggerAdminSeed();
      setActionMsg(res.message);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to run curriculum seed.");
    }
  };

  const handleRoleChange = async (userId: string, roleName: string) => {
    setErrorMsg(null);
    setActionMsg(null);
    try {
      const res = await updateAdminUserRole(userId, roleName);
      setActionMsg(res.message);
      await queryClient.invalidateQueries({ queryKey: ["admin", "users"] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to update role.");
    }
  };

  const handleToggleActive = async (userId: string, nextActive: boolean) => {
    setErrorMsg(null);
    setActionMsg(null);
    try {
      await updateAdminUserStatus(userId, nextActive);
      setActionMsg(`Account ${nextActive ? "activated" : "deactivated"}.`);
      await queryClient.invalidateQueries({ queryKey: ["admin", "users"] });
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to update account status.");
    }
  };

  return (
    <div className="space-y-8">
      <div className="border-b border-[var(--border-default)] pb-5">
        <p className="font-mono text-xs uppercase tracking-wider text-[var(--color-accent)]">
          MFA-Protected Administration
        </p>
        <h1 className="mt-1 text-2xl font-bold sm:text-3xl">Admin Console</h1>
      </div>

      <div className="flex flex-wrap gap-2">
        {(
          [
            ["cohort", "Anonymized Cohort"],
            ["users", "Students & Roles"],
            ["curriculum", "Curriculum & Tracks"],
            ["audit", "Audit Events"],
          ] as const
        ).map(([id, label]) => (
          <button
            key={id}
            type="button"
            onClick={() => setTab(id)}
            className={`rounded-md px-3 py-1.5 text-xs font-medium ${
              tab === id
                ? "bg-[var(--color-primary)] text-[var(--color-primary-fg)]"
                : "border border-[var(--border-default)] bg-[var(--bg-surface)] text-[var(--text-secondary)]"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {actionMsg && (
        <div className="rounded-md border border-[var(--color-success)]/40 bg-[var(--bg-surface)] p-3 text-xs text-[var(--color-success)]">
          {actionMsg}
        </div>
      )}
      {errorMsg && (
        <div role="alert" className="rounded-md border border-[var(--color-error)]/40 bg-[var(--bg-surface)] p-3 text-xs text-[var(--color-error)]">
          {errorMsg}
        </div>
      )}

      {tab === "cohort" && cohortQuery.data && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">
            <div className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-4">
              <p className="font-mono text-xs text-[var(--text-secondary)]">Total Students</p>
              <p className="mt-1 font-mono text-xl font-semibold">
                {cohortQuery.data.total_students}
              </p>
            </div>
            <div className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-4">
              <p className="font-mono text-xs text-[var(--text-secondary)]">Avg Skill DNA</p>
              <p className="mt-1 font-mono text-xl font-semibold">
                {cohortQuery.data.average_skill_dna_score ?? "—"}%
              </p>
            </div>
            <div className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-4">
              <p className="font-mono text-xs text-[var(--text-secondary)]">DSA Mastered</p>
              <p className="mt-1 font-mono text-xl font-semibold">
                {cohortQuery.data.dsa_mastered_records}
              </p>
            </div>
            <div className="rounded-md border border-[var(--border-default)] bg-[var(--bg-surface)] p-4">
              <p className="font-mono text-xs text-[var(--text-secondary)]">Linked Codeforces</p>
              <p className="mt-1 font-mono text-xl font-semibold">
                {cohortQuery.data.linked_codeforces_accounts}
              </p>
            </div>
          </div>

          <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5">
            <h2 className="text-sm font-semibold uppercase tracking-wide">
              Department Breakdown (Anonymized)
            </h2>
            <div className="mt-3 space-y-2 font-mono text-xs">
              {cohortQuery.data.departments.map((d) => (
                <div key={d.department} className="flex justify-between border-b border-[var(--border-default)]/40 py-1.5">
                  <span>{d.department}</span>
                  <span>{d.student_count}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {tab === "users" && (
        <div className="overflow-x-auto rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5">
          <div className="flex items-center gap-2 pb-3">
            <Users className="h-4 w-4 text-[var(--color-accent)]" />
            <h2 className="text-base font-semibold">Account &amp; Role Management</h2>
          </div>
          <table className="w-full text-left font-mono text-xs">
            <thead>
              <tr className="border-b border-[var(--border-default)] text-[var(--text-secondary)]">
                <th className="py-2">Email</th>
                <th className="py-2">Role</th>
                <th className="py-2">Status</th>
                <th className="py-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {usersQuery.data?.map((u) => (
                <tr key={u.id} className="border-b border-[var(--border-default)]/50">
                  <td className="py-2.5 pr-3">{u.email}</td>
                  <td className="py-2.5 pr-3">
                    <select
                      aria-label={`Role for ${u.email}`}
                      value={u.role}
                      onChange={(e) => void handleRoleChange(u.id, e.target.value)}
                      className="rounded border border-[var(--border-default)] bg-[var(--bg-canvas)] px-2 py-1"
                    >
                      <option value="STUDENT">STUDENT</option>
                      <option value="ADMIN">ADMIN</option>
                      <option value="MENTOR">MENTOR</option>
                      <option value="INSTRUCTOR">INSTRUCTOR</option>
                    </select>
                  </td>
                  <td className="py-2.5 pr-3">{u.is_active ? "ACTIVE" : "DISABLED"}</td>
                  <td className="py-2.5">
                    <button
                      type="button"
                      onClick={() => void handleToggleActive(u.id, !u.is_active)}
                      className="rounded border border-[var(--border-default)] px-2 py-1 hover:bg-[var(--bg-subtle)]"
                    >
                      {u.is_active ? "Disable" : "Enable"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === "curriculum" && (
        <div className="rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5 space-y-4">
          <div className="flex items-center gap-2">
            <Database className="h-4 w-4 text-[var(--color-accent)]" />
            <h2 className="text-base font-semibold">Curriculum, Lessons &amp; Career Tracks</h2>
          </div>
          <p className="text-xs text-[var(--text-secondary)]">
            Run the idempotent seed to synchronize the 15-stage DSA taxonomy, 20 core C++ lessons,
            11 Skill DNA categories, and Career Tracks.
          </p>
          <button
            type="button"
            onClick={() => void handleSeed()}
            className="rounded-md bg-[var(--color-primary)] px-4 py-2 text-xs font-semibold text-[var(--color-primary-fg)]"
          >
            Sync Curriculum &amp; Career Track Seed
          </button>
        </div>
      )}

      {tab === "audit" && (
        <div className="overflow-x-auto rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-5">
          <h2 className="pb-3 text-base font-semibold">Security &amp; Curriculum Audit Log</h2>
          <table className="w-full text-left font-mono text-xs">
            <thead>
              <tr className="border-b border-[var(--border-default)] text-[var(--text-secondary)]">
                <th className="py-2">Timestamp</th>
                <th className="py-2">Event</th>
                <th className="py-2">Target</th>
                <th className="py-2">IP</th>
              </tr>
            </thead>
            <tbody>
              {auditQuery.data?.map((ev) => (
                <tr key={ev.id} className="border-b border-[var(--border-default)]/50">
                  <td className="py-2 pr-3">{new Date(ev.created_at).toLocaleString()}</td>
                  <td className="py-2 pr-3">{ev.event_type}</td>
                  <td className="py-2 pr-3">{ev.target_type ?? "—"}</td>
                  <td className="py-2">{ev.ip_address ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
