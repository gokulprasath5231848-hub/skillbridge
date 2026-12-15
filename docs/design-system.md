# Design System & Anti-AI UI Rules — CIT SkillBridge

## 1. Strict Anti-AI Rules (Mandatory)
- **Forbidden Fonts:** Never use `Inter`.
- **Forbidden Visual Clichés:** No purple-to-blue gradients, no glowing orbs/blur blobs, no glassmorphism (`backdrop-filter: blur` cards), no decorative floating badges.
- **Forbidden Content Patterns:** No emoji icons (use crisp 1.5px stroke SVG icons), no three-equal-feature-cards-in-a-row grids, no single italicized words in headlines, no made-up stats or fabricated testimonials, no generic hype or vague filler copy.
- **Copy Standard:** Use plain, specific, engineering-focused language tied directly to real student tasks and measurable outcomes.

## 2. Color Palette (CSS Design Tokens)
- **1 Primary Color:** `#0F2942` (Deep Slate Ink — primary buttons, active states, structural emphasis; dark mode primary action `#2B5B84` / `#E6EDF5` contrast)
- **1 Accent Color:** `#D95D24` (Signal Copper — active learning indicators, CTA focus, key progress highlights)
- **Light Mode Neutrals:**
  - Canvas Background: `#F8F7F4`
  - Elevated Surface: `#FFFFFF`
  - Subtle Surface: `#F1EFEA`
  - Border: `#E2E0DA`
  - Text Primary: `#16181D`
  - Text Secondary: `#525866`
- **Dark Mode Neutrals:**
  - Canvas Background: `#0E1116`
  - Elevated Surface: `#161B22`
  - Subtle Surface: `#1D242E`
  - Border: `#282F3A`
  - Text Primary: `#EDF0F5`
  - Text Secondary: `#9AA4B2`
- **Functional Semantic Tokens:**
  - Verified / Mastered: `#1F7A4C`
  - Needs Revision / Warning: `#B45309`
  - Error / Blocked: `#B91C1C`

## 3. Typography Pairing
- **Display / Headings:** `'Space Grotesk', system-ui, sans-serif` (tight tracking `-0.02em`, strong weight contrast `600`/`700`)
- **Body / UI:** `'Plus Jakarta Sans', system-ui, sans-serif` (15px–16px base, `1.6` line-height for readability)
- **Monospace / Code / Metrics:** `'JetBrains Mono', ui-monospace, monospace` (C++ code, Big-O notation, ratings, submission IDs, tabular-nums)

## 4. Layout & Structural Principles
- **One Purpose Per Section:** Never stack identical card grids. Use purposeful layouts: asymmetric splits (e.g., 7/5 or 8/4), structured data tables, interactive DAG/tree explorers, and focused workspaces.
- **Intentional Asymmetry & Whitespace:** Break symmetry intentionally in landing/overview/dashboard views and maintain generous whitespace (`24px`–`48px` section rhythm).
- **Responsive Verification Widths:** Must be verified with zero horizontal overflow and clean touch targets at `360px`, `375px`, `390px`, `768px`, `1024px`, and `1440px`.
- **Proof & Media:** Use realistic product previews, actual C++ lesson/complexity walkthroughs, and transparent data-source/verification signals rather than stock clichés.
