import { ReactNode, useEffect, useState } from "react";
import { NavLink } from "react-router-dom";
import {
  Activity,
  BookOpen,
  Compass,
  LayoutDashboard,
  LogOut,
  Menu,
  Moon,
  Shield,
  Sun,
  Target,
  Terminal,
  User,
  X,
} from "lucide-react";
import { useAuth } from "../hooks/useAuth";
import { useTheme } from "../hooks/useTheme";

interface AppShellProps {
  children: ReactNode;
}

const NAV_ITEMS = [
  { to: "/", label: "Overview", icon: LayoutDashboard },
  { to: "/dashboard", label: "Dashboard", icon: Activity },
  { to: "/skill-dna", label: "Skill DNA", icon: Activity },
  { to: "/dsa", label: "DSA Mastery", icon: BookOpen },
  { to: "/roadmap", label: "My Roadmap", icon: Compass },
  { to: "/missions", label: "Daily Missions", icon: Target },
  { to: "/competitive", label: "Competitive Tracker", icon: Terminal },
  { to: "/profile", label: "Profile", icon: User },
];

export function AppShell({ children }: AppShellProps) {
  const { theme, toggleTheme } = useTheme();
  const { user, signOut } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    if (!mobileOpen) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setMobileOpen(false);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [mobileOpen]);

  return (
    <div className="min-h-screen flex flex-col bg-[var(--bg-canvas)] text-[var(--text-primary)]">
      <header className="sticky top-0 z-30 border-b border-[var(--border-default)] bg-[var(--bg-surface)]">
        <div className="mx-auto flex max-w-7xl items-center justify-between gap-2 px-3 py-2.5 sm:px-6 lg:px-8">
          <div className="flex min-w-0 items-center gap-2.5">
            <button
              type="button"
              onClick={() => setMobileOpen((open) => !open)}
              className="sb-press inline-flex min-h-[40px] min-w-[40px] items-center justify-center rounded-md border border-[var(--border-default)] p-2 text-[var(--text-primary)] lg:hidden"
              aria-expanded={mobileOpen}
              aria-controls="mobile-nav-drawer"
              aria-label={mobileOpen ? "Close navigation menu" : "Open navigation menu"}
            >
              {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </button>
            <div className="flex min-w-0 items-baseline gap-2">
              <span className="inline-block h-2.5 w-2.5 shrink-0 rounded-sm bg-[var(--color-accent)]" />
              <span className="truncate text-base font-bold tracking-tight sm:text-lg">
                CIT SkillBridge
              </span>
              <span className="hidden font-mono text-xs text-[var(--text-secondary)] sm:inline">
                v0.1.0
              </span>
            </div>
          </div>

          <nav className="hidden items-center gap-1 lg:flex" aria-label="Primary">
            {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                className={({ isActive }) =>
                  `sb-press inline-flex items-center gap-2 rounded-md px-2.5 py-1.5 text-sm font-medium ${
                    isActive
                      ? "bg-[var(--color-primary)] text-[var(--color-primary-fg)]"
                      : "text-[var(--text-secondary)] hover:bg-[var(--bg-subtle)] hover:text-[var(--text-primary)]"
                  }`
                }
              >
                <Icon className="h-4 w-4" strokeWidth={1.75} />
                {label}
              </NavLink>
            ))}
            {user?.role === "ADMIN" && (
              <NavLink
                to="/admin"
                className={({ isActive }) =>
                  `sb-press inline-flex items-center gap-1.5 rounded-md px-2.5 py-1.5 text-sm font-medium ${
                    isActive
                      ? "bg-[var(--color-primary)] text-[var(--color-primary-fg)]"
                      : "text-[var(--text-secondary)] hover:bg-[var(--bg-subtle)] hover:text-[var(--text-primary)]"
                  }`
                }
              >
                <Shield className="h-4 w-4" strokeWidth={1.75} />
                Admin
              </NavLink>
            )}
          </nav>

          <div className="flex shrink-0 items-center gap-1.5 sm:gap-2">
            {user ? (
              <button
                type="button"
                onClick={() => void signOut()}
                className="sb-press inline-flex min-h-[36px] items-center gap-1.5 rounded-md border border-[var(--border-default)] px-2.5 py-1.5 text-xs font-medium text-[var(--text-primary)] hover:border-[var(--color-primary)] sm:px-3"
              >
                <LogOut className="h-3.5 w-3.5" />
                <span className="hidden sm:inline">Sign out</span>
              </button>
            ) : (
              <NavLink
                to="/login"
                className="sb-press inline-flex min-h-[36px] items-center rounded-md bg-[var(--color-primary)] px-2.5 py-1.5 text-xs font-semibold text-[var(--color-primary-fg)] sm:px-3"
              >
                Sign in
              </NavLink>
            )}
            <button
              type="button"
              onClick={toggleTheme}
              className="sb-press inline-flex min-h-[36px] items-center gap-1.5 rounded-md border border-[var(--border-default)] bg-[var(--bg-subtle)] px-2.5 py-1.5 text-xs font-medium text-[var(--text-primary)] hover:border-[var(--color-primary)] sm:px-3"
              aria-label={`Switch to ${theme === "light" ? "dark" : "light"} mode`}
            >
              {theme === "light" ? (
                <>
                  <Moon className="h-3.5 w-3.5" />
                  <span className="hidden sm:inline">Dark</span>
                </>
              ) : (
                <>
                  <Sun className="h-3.5 w-3.5" />
                  <span className="hidden sm:inline">Light</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* Smooth CSS Grid Expand/Collapse Mobile Drawer */}
        <div
          id="mobile-nav-drawer"
          className={`sb-drawer grid transition-[grid-template-rows,opacity] duration-200 ease-out lg:hidden ${
            mobileOpen ? "grid-rows-[1fr] opacity-100" : "pointer-events-none grid-rows-[0fr] opacity-0"
          }`}
          aria-hidden={!mobileOpen}
        >
          <div className="overflow-hidden">
            <nav
              className="border-t border-[var(--border-default)] bg-[var(--bg-surface)] px-4 py-3"
              aria-label="Mobile navigation"
            >
              <div className="flex flex-col gap-1">
                {NAV_ITEMS.map(({ to, label, icon: Icon }) => (
                  <NavLink
                    key={to}
                    to={to}
                    tabIndex={mobileOpen ? 0 : -1}
                    onClick={() => setMobileOpen(false)}
                    className={({ isActive }) =>
                      `sb-press inline-flex min-h-[44px] items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium ${
                        isActive
                          ? "bg-[var(--color-primary)] text-[var(--color-primary-fg)]"
                          : "text-[var(--text-secondary)] hover:bg-[var(--bg-subtle)]"
                      }`
                    }
                  >
                    <Icon className="h-4 w-4" strokeWidth={1.75} />
                    {label}
                  </NavLink>
                ))}
                {user?.role === "ADMIN" && (
                  <NavLink
                    to="/admin"
                    tabIndex={mobileOpen ? 0 : -1}
                    onClick={() => setMobileOpen(false)}
                    className={({ isActive }) =>
                      `sb-press inline-flex min-h-[44px] items-center gap-2.5 rounded-md px-3 py-2 text-sm font-medium ${
                        isActive
                          ? "bg-[var(--color-primary)] text-[var(--color-primary-fg)]"
                          : "text-[var(--text-secondary)] hover:bg-[var(--bg-subtle)]"
                      }`
                    }
                  >
                    <Shield className="h-4 w-4" strokeWidth={1.75} />
                    Admin
                  </NavLink>
                )}
              </div>
            </nav>
          </div>
        </div>
      </header>

      <main className="sb-page-enter mx-auto w-full max-w-7xl flex-1 px-4 py-8 sm:px-6 lg:px-8">
        {children}
      </main>
    </div>
  );
}
