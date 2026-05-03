| Name | Description |
|------|-------------|
| design-system | Step-by-step guide to apply the Fusion design system correctly. Covers font loading, color tokens, CSS variables, dark mode, and design token compliance. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Design System Skill (React / TypeScript)

> Step-by-step guide to apply the Fusion design system correctly.

---

> **Navigation:** [← orchestra](../orchestra.md)


## Step 0 — Read Design Tokens First

**Before writing or fixing any UI code**, read `./design/tokens-web.json` at the project root.
This file is the canonical source of truth for all color, typography, spacing, radius, and shadow values.

```
./design/tokens-web.json   ← read this FIRST
```

Then trace the token chain:
1. `tokens-web.json` defines the raw values
2. `src/styles/variables.css` implements them as CSS variables (`:root` and `.dark`)
3. `src/styles/theme.css` (`@theme inline`) maps them to Tailwind utility classes

Never invent token values — if a value is not in `tokens-web.json`, it does not belong in the UI.

---

## Step 1 — Verify Font is Loaded

Check `apps/web/index.html`. The following must exist inside `<head>`:

```html
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
```

If missing → add it. No font = entire UI uses system fallback.

---

## Step 2 — Verify CSS Variables

Open `src/styles/variables.css`. Confirm all token groups exist under `:root` AND `.dark`.

Required groups: base colors (`--base-*`), semantic colors (`--primary`, `--background`, `--foreground`, etc.), sidebar (`--sidebar-*`), radius (`--radius-*`), typography (`--text-*`).

If any group is missing → add to `variables.css` referencing `design/tokens-web.json` as the source of truth.

---

## Step 3 — Verify Theme Aliases

Open `src/styles/theme.css`. The `@theme inline` block must have a `--color-*` alias for every CSS variable used in Tailwind classes.

If a new semantic color is added to `variables.css` but missing from `theme.css` → add the alias.

---

## Step 4 — Replace Hardcoded Values

Scan the component for:
- Raw hex → `#0d5eba`, `rgb(...)` → replace with token class
- Tailwind default palette → `blue-500`, `gray-200` → replace with `primary-500`, `neutral-200`
- Arbitrary values → `text-[14px]`, `p-[16px]` → replace with `text-p14`, `p-4`

Use the quick-reference table:

| Hex | Tailwind token class |
|-----|---------------------|
| Primary blue | `bg-primary-500` / `text-primary-500` |
| Neutral gray | `bg-neutral-*` / `text-neutral-*` |
| Surface | `bg-background`, `bg-card`, `bg-muted` |
| Text | `text-foreground`, `text-muted-foreground` |
| Border | `border-border` |
| Error/danger | `bg-error-500`, `text-error-500` |
| Warning | `bg-warning-500`, `text-warning-500` |
| Success | `bg-success-500`, `text-success-500` |

---

## Step 5 — Dark Mode Verification

Toggle dark mode (add `.dark` class to `<html>`). Verify:
- No element appears transparent or invisible
- Text contrast is sufficient
- All sidebar, card, and modal surfaces have the correct dark background

---

## Step 6 — Typography Application

Apply typography scale to headings and text:

```tsx
<h1 className="text-h3 font-semibold">Page Title</h1>
<p className="text-p14 text-muted-foreground">Description text</p>
<span className="text-p12 text-muted-foreground">Caption</span>
```

---

## Common Fix Patterns

### Fix: sidebar transparent

Missing `--sidebar-*` variables → add to `variables.css` + alias in `theme.css`.

### Fix: wrong font rendering

Missing Google Fonts link in `index.html` → add preconnect + stylesheet link.

### Fix: color mismatch vs design

Component uses `bg-blue-500` → replace with `bg-primary-500`.

### Fix: dark mode broken

A CSS variable is defined in `:root` but not in `.dark` → add it.
