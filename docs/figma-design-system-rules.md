# Figma Design System Rules — CIT SkillBridge

This document defines the exact frontend architecture, design tokens, component patterns, and styling conventions for **CIT SkillBridge** so Figma designs (via the Figma MCP server) can be translated into production code with zero drift.

---

## 1. Token Definitions

- **Location:**
  - Runtime CSS Custom Properties: `frontend/src/index.css`
  - Human-readable Design Specification: `docs/design-system.md`
  - Font Imports: `frontend/index.html` (Google Fonts)
- **Format & Structure:**
  - Standard CSS Custom Properties under `:root` (Light Mode) and `.dark` (Dark Mode), consumed directly inside Tailwind v4 arbitrary value utilities (e.g., `bg-[var(--bg-surface)]`, `text-[var(--text-primary)]`, `border-[var(--border-default)]`).
  - No Style Dictionary or JSON token build pipeline is currently used; tokens are edited directly in `frontend/src/index.css`.

```css
/* frontend/src/index.css */
:root {
  --bg-canvas: #f8f7f4;
  --bg-surface: #ffffff;
  --bg-subtle: #f1efea;
  --border-default: #e2e0da;
  --text-primary: #16181d;
  --text-secondary: #525866;
  --color-primary: #0f2942;
  --color-primary-fg: #ffffff;
  --color-accent: #d95d24;
  --color-success: #1f7a4c;
  --color-warning: #b45309;
  --color-error: #b91c1c;

  --font-display: "Space Grotesk", system-ui, -apple-system, sans-serif;
  --font-body: "Plus Jakarta Sans", system-ui, -apple-system, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, monospace;
}

.dark {
  --bg-canvas: #0e1116;
  --bg-surface: #161b22;
  --bg-subtle: #1d242e;
  --border-default: #282f3a;
  --text-primary: #edf0f5;
  --text-secondary: #9aa4b2;
  --color-primary: #2b5b84;
  --color-primary-fg: #ffffff;
  --color-accent: #e56b32;
  --color-success: #2ea066;
  --color-warning: #d97706;
  --color-error: #dc2626;
}
```

### Strict Visual & Anti-AI Guardrails (`docs/design-system.md`)
- **Never** use `Inter`, purple-to-blue gradients, glowing blur orbs, glassmorphism (`backdrop-filter: blur`), emoji icons, or 3-equal-feature-card grids.
- **Typography Pairing:** `Space Grotesk` (headings, `-0.02em` tracking) + `Plus Jakarta Sans` (body, `1.6` line-height) + `JetBrains Mono` (code, Big-O complexity, ratings, tabular metrics).

---

## 2. Component Library

- **Locations:**
  - Layout Shells: `frontend/src/layouts/AppShell.tsx`
  - Page Views: `frontend/src/pages/` (`FoundationPage.tsx`, `AuthPages.tsx`, `ProfilePage.tsx`, `DsaExplorerPage.tsx`, `DsaTopicDetailPage.tsx`)
  - Planned Shared Primitives Directory: `frontend/src/components/` & `frontend/src/features/`
- **Architecture:**
  - Functional React 18 TypeScript components (`strict: true` in `frontend/tsconfig.json`).
  - Props typed with explicit `interface` declarations; state managed via React hooks (`useState`, `useEffect`, `useMemo`) and `@tanstack/react-query` for server state.
  - No Storybook is installed; component behavior is verified via Vitest + React Testing Library (`frontend/src/App.test.tsx`).

```tsx
// Pattern from frontend/src/layouts/AppShell.tsx
interface AppShellProps {
  children: ReactNode;
}

export function AppShell({ children }: AppShellProps) {
  const { theme, toggleTheme } = useTheme();
  const { user, signOut } = useAuth();
  ...
}
```

---

## 3. Frameworks & Libraries

Defined in `frontend/package.json` and `frontend/vite.config.ts`:
- **UI Framework:** React `^18.3.1` with `react-router-dom` `^6.28.0`
- **Data Fetching / Caching:** `@tanstack/react-query` `^5.60.0`
- **Styling:** Tailwind CSS v4 (`tailwindcss` `^4.0.0`) via `@tailwindcss/vite` plugin
- **Icons:** `lucide-react` `^0.460.0`
- **Build & Bundler:** Vite `^6.0.1` + TypeScript `^5.6.3` (`npm run build` runs `tsc -b && vite build`)
- **Testing:** Vitest `^2.1.5`, `@testing-library/react` `^16.0.1`, `jsdom` `^25.0.1`

---

## 4. Asset Management

- **Current State:** Static assets are minimal; typography is loaded from Google Fonts in `frontend/index.html`, and icons are inline SVGs rendered by `lucide-react`.
- **Hosting & Optimization:** Production builds output hashed static bundles to `frontend/dist/` via Vite (`vite build`) and are deployed to **Netlify** (`netlify.toml` at repo root).
- **Security Policy (`netlify.toml`):** Content Security Policy restricts images to `img-src 'self' data:` and fonts to `'self' https://fonts.gstatic.com`. Any future Figma image/SVG exports must be placed in `frontend/public/` or `frontend/src/assets/` and imported via ES modules—never hotlinked from external unapproved CDNs.

---

## 5. Icon System

- **Library:** `lucide-react` (1.5px–1.75px stroke SVG icons).
- **Usage Convention:** Import named PascalCase icon components directly from `"lucide-react"`, sizing with Tailwind `h-3.5 w-3.5` or `h-4 w-4` classes. Emoji icons are strictly forbidden.

```tsx
import { GitBranch, Layers, Lock, Search, Unlock } from "lucide-react";

<GitBranch className="h-3.5 w-3.5" />
```

---

## 6. Styling Approach

- **Methodology:** Tailwind CSS v4 utility-first styling paired with CSS custom properties (`var(--...)`) for theme switching.
- **Global Styles:** `frontend/src/index.css` imports `@import "tailwindcss";`, defines `:root` and `.dark` tokens, and sets base `body`, `h1–h4`, and `code/pre` typography rules.
- **Responsive Design:** Mobile-first Tailwind breakpoints (`sm:`, `md:`, `lg:`) with a 12-column CSS Grid (`grid-cols-1 lg:grid-cols-12`) for intentional asymmetry (e.g., 7/5 hero split in `FoundationPage.tsx`, 4/8 workspace split in `DsaExplorerPage.tsx` and `DsaTopicDetailPage.tsx`).
- **Required Responsive Widths:** `360px`, `375px`, `390px`, `768px`, `1024px`, `1440px`.

---

## 7. Project Structure

```text
frontend/
├── index.html                  # Google Fonts (Space Grotesk, Plus Jakarta Sans, JetBrains Mono)
├── package.json                # React 18, Vite 6, Tailwind v4, TanStack Query, Lucide
├── tsconfig.json               # Strict TypeScript config
├── vite.config.ts              # Vite + Tailwind v4 + Vitest config
└── src/
    ├── App.tsx                 # BrowserRouter + QueryClientProvider + Route table
    ├── index.css               # Design tokens (:root / .dark) + base typography
    ├── hooks/
    │   ├── useAuth.ts          # Session-backed user query & signOut
    │   └── useTheme.ts         # Light/dark class toggle persisted in localStorage
    ├── layouts/
    │   └── AppShell.tsx        # Sticky header, responsive mobile drawer, theme/auth controls
    ├── pages/
    │   ├── FoundationPage.tsx  # 7/5 asymmetric overview + live /health + C++ preview
    │   ├── AuthPages.tsx       # Login, Register, Forgot/Reset Password, Admin MFA
    │   ├── ProfilePage.tsx     # Student profile, study budget, privacy settings
    │   ├── DsaExplorerPage.tsx # 15-stage explorer + Prerequisite DAG view
    │   └── DsaTopicDetailPage.tsx # 6-step learning flow + visualizer + checkpoint
    └── services/
        └── api.ts              # Typed fetch wrapper with credentials: "include" & X-CSRF-Token
```

## 8. Figma-to-Code Workflow Rules
1. Always map Figma color styles to existing `var(--bg-*)`, `var(--text-*)`, `var(--color-primary)`, and `var(--color-accent)` tokens—never hardcode raw hex values in TSX components.
2. Translate Figma auto-layout frames into Tailwind `flex` / `grid` containers preserving the `lg:grid-cols-12` asymmetric splits (`7/5` or `4/8`).
3. Replace any Figma vector icons with matching `lucide-react` components (`strokeWidth={1.75}`).
4. Preserve all existing `useAuth()`, `services/api.ts` CSRF handling, and accessible `aria-*` / `<label htmlFor=...>` attributes when redesigning views.
