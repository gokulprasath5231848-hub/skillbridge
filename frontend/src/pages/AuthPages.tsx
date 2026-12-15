import { FormEvent, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useQueryClient } from "@tanstack/react-query";
import { KeyRound, Lock, ShieldAlert, UserPlus } from "lucide-react";
import {
  forgotPassword,
  loginUser,
  registerStudent,
  resetPassword,
  verifyMfa,
} from "../services/api";

export function LoginPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const res = await loginUser({ email, password });
      await queryClient.invalidateQueries({ queryKey: ["auth", "me"] });
      if (res.mfa_required) {
        navigate("/mfa-verify");
      } else {
        navigate("/profile");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to sign in.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-md rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
      <div className="flex items-center gap-2 border-b border-[var(--border-default)] pb-4">
        <Lock className="h-4 w-4 text-[var(--color-accent)]" />
        <h1 className="text-xl font-bold">Sign in to CIT SkillBridge</h1>
      </div>

      <form onSubmit={handleSubmit} className="mt-5 space-y-4">
        {error && (
          <div role="alert" className="rounded-md border border-[var(--color-error)]/40 bg-[var(--bg-subtle)] p-3 text-xs text-[var(--color-error)]">
            {error}
          </div>
        )}
        <div>
          <label htmlFor="login-email" className="block text-xs font-medium text-[var(--text-secondary)]">
            Email address
          </label>
          <input
            id="login-email"
            type="email"
            required
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label htmlFor="login-password" className="block text-xs font-medium text-[var(--text-secondary)]">
            Password
          </label>
          <input
            id="login-password"
            type="password"
            required
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
          />
        </div>
        <button
          type="submit"
          disabled={submitting}
          className="w-full rounded-md bg-[var(--color-primary)] px-4 py-2.5 text-sm font-semibold text-[var(--color-primary-fg)] disabled:opacity-60"
        >
          {submitting ? "Signing in..." : "Sign in"}
        </button>
      </form>

      <div className="mt-4 flex items-center justify-between text-xs text-[var(--text-secondary)]">
        <Link to="/register" className="hover:underline">Create student account</Link>
        <Link to="/forgot-password" className="hover:underline">Reset password</Link>
      </div>
    </div>
  );
}

export function RegisterPage() {
  const navigate = useNavigate();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [department, setDepartment] = useState("CSE");
  const [academicYear, setAcademicYear] = useState(2);
  const [weeklyHours, setWeeklyHours] = useState(10);
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await registerStudent({
        full_name: fullName,
        email,
        password,
        department,
        academic_year: academicYear,
        weekly_study_hours: weeklyHours,
      });
      navigate("/login");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Registration failed.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-lg rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
      <div className="flex items-center gap-2 border-b border-[var(--border-default)] pb-4">
        <UserPlus className="h-4 w-4 text-[var(--color-accent)]" />
        <h1 className="text-xl font-bold">Student Registration</h1>
      </div>

      <form onSubmit={handleSubmit} className="mt-5 space-y-4">
        {error && (
          <div role="alert" className="rounded-md border border-[var(--color-error)]/40 bg-[var(--bg-subtle)] p-3 text-xs text-[var(--color-error)]">
            {error}
          </div>
        )}
        <div>
          <label htmlFor="reg-name" className="block text-xs font-medium text-[var(--text-secondary)]">
            Full name
          </label>
          <input
            id="reg-name"
            type="text"
            required
            minLength={2}
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label htmlFor="reg-email" className="block text-xs font-medium text-[var(--text-secondary)]">
            College or personal email
          </label>
          <input
            id="reg-email"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label htmlFor="reg-password" className="block text-xs font-medium text-[var(--text-secondary)]">
            Password (minimum 10 characters)
          </label>
          <input
            id="reg-password"
            type="password"
            required
            minLength={10}
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
          />
        </div>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
          <div>
            <label htmlFor="reg-dept" className="block text-xs font-medium text-[var(--text-secondary)]">
              Department
            </label>
            <input
              id="reg-dept"
              type="text"
              value={department}
              onChange={(e) => setDepartment(e.target.value)}
              className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label htmlFor="reg-year" className="block text-xs font-medium text-[var(--text-secondary)]">
              Academic year
            </label>
            <input
              id="reg-year"
              type="number"
              min={1}
              max={5}
              value={academicYear}
              onChange={(e) => setAcademicYear(Number(e.target.value))}
              className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label htmlFor="reg-hours" className="block text-xs font-medium text-[var(--text-secondary)]">
              Weekly study hrs
            </label>
            <input
              id="reg-hours"
              type="number"
              min={1}
              max={80}
              value={weeklyHours}
              onChange={(e) => setWeeklyHours(Number(e.target.value))}
              className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
            />
          </div>
        </div>
        <button
          type="submit"
          disabled={submitting}
          className="w-full rounded-md bg-[var(--color-primary)] px-4 py-2.5 text-sm font-semibold text-[var(--color-primary-fg)] disabled:opacity-60"
        >
          {submitting ? "Creating account..." : "Create student account"}
        </button>
      </form>

      <p className="mt-4 text-xs text-[var(--text-secondary)]">
        Already registered? <Link to="/login" className="underline">Sign in</Link>
      </p>
    </div>
  );
}

export function ForgotPasswordPage() {
  const [email, setEmail] = useState("");
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    const res = await forgotPassword(email);
    setStatusMsg(res.message);
  };

  return (
    <div className="mx-auto max-w-md rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
      <div className="flex items-center gap-2 border-b border-[var(--border-default)] pb-4">
        <KeyRound className="h-4 w-4 text-[var(--color-accent)]" />
        <h1 className="text-xl font-bold">Password Recovery</h1>
      </div>
      <form onSubmit={handleSubmit} className="mt-5 space-y-4">
        {statusMsg && (
          <div className="rounded-md border border-[var(--color-success)]/40 bg-[var(--bg-subtle)] p-3 text-xs">
            {statusMsg}
          </div>
        )}
        <div>
          <label htmlFor="forgot-email" className="block text-xs font-medium text-[var(--text-secondary)]">
            Account email
          </label>
          <input
            id="forgot-email"
            type="email"
            required
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
          />
        </div>
        <button
          type="submit"
          className="w-full rounded-md bg-[var(--color-primary)] px-4 py-2.5 text-sm font-semibold text-[var(--color-primary-fg)]"
        >
          Request reset link
        </button>
      </form>
    </div>
  );
}

export function ResetPasswordPage() {
  const navigate = useNavigate();
  const [token, setToken] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await resetPassword({ token, new_password: newPassword });
      navigate("/login");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Reset failed.");
    }
  };

  return (
    <div className="mx-auto max-w-md rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
      <h1 className="text-xl font-bold">Set New Password</h1>
      <form onSubmit={handleSubmit} className="mt-5 space-y-4">
        {error && (
          <div role="alert" className="rounded-md border border-[var(--color-error)]/40 bg-[var(--bg-subtle)] p-3 text-xs text-[var(--color-error)]">
            {error}
          </div>
        )}
        <div>
          <label htmlFor="reset-token" className="block text-xs font-medium text-[var(--text-secondary)]">
            Reset token
          </label>
          <input
            id="reset-token"
            type="text"
            required
            value={token}
            onChange={(e) => setToken(e.target.value)}
            className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 font-mono text-xs"
          />
        </div>
        <div>
          <label htmlFor="reset-pass" className="block text-xs font-medium text-[var(--text-secondary)]">
            New password (minimum 10 characters)
          </label>
          <input
            id="reset-pass"
            type="password"
            required
            minLength={10}
            value={newPassword}
            onChange={(e) => setNewPassword(e.target.value)}
            className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 text-sm"
          />
        </div>
        <button
          type="submit"
          className="w-full rounded-md bg-[var(--color-primary)] px-4 py-2.5 text-sm font-semibold text-[var(--color-primary-fg)]"
        >
          Update password
        </button>
      </form>
    </div>
  );
}

export function MfaVerifyPage() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [code, setCode] = useState("");
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      await verifyMfa(code);
      await queryClient.invalidateQueries({ queryKey: ["auth", "me"] });
      navigate("/profile");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Invalid MFA code.");
    }
  };

  return (
    <div className="mx-auto max-w-md rounded-lg border border-[var(--border-default)] bg-[var(--bg-surface)] p-6">
      <div className="flex items-center gap-2 border-b border-[var(--border-default)] pb-4">
        <ShieldAlert className="h-4 w-4 text-[var(--color-accent)]" />
        <h1 className="text-xl font-bold">Administrator MFA Verification</h1>
      </div>
      <form onSubmit={handleSubmit} className="mt-5 space-y-4">
        {error && (
          <div role="alert" className="rounded-md border border-[var(--color-error)]/40 bg-[var(--bg-subtle)] p-3 text-xs text-[var(--color-error)]">
            {error}
          </div>
        )}
        <div>
          <label htmlFor="mfa-code" className="block text-xs font-medium text-[var(--text-secondary)]">
            6-digit authenticator code
          </label>
          <input
            id="mfa-code"
            type="text"
            inputMode="numeric"
            pattern="\d{6}"
            maxLength={6}
            required
            value={code}
            onChange={(e) => setCode(e.target.value)}
            className="mt-1 w-full rounded-md border border-[var(--border-default)] bg-[var(--bg-canvas)] px-3 py-2 font-mono text-base tracking-widest"
          />
        </div>
        <button
          type="submit"
          className="w-full rounded-md bg-[var(--color-primary)] px-4 py-2.5 text-sm font-semibold text-[var(--color-primary-fg)]"
        >
          Verify and continue
        </button>
      </form>
    </div>
  );
}
