| Name | Description |
|------|-------------|
| switch-theme | Step-by-step guide to switch design system themes in a React/TypeScript app using the `python .ai switch theme` CLI command. Covers token conversion, variables.css structure, dark mode, and font verification. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Switch Theme Skill (React / TypeScript)

> Apply a different design system theme (Tactical or Fusion) to a React app by converting `design-token.json` directly into `src/styles/variables.css`.

---

## When to Use This Skill

Use this skill when:
- Switching between the **Tactical** (dark-native, Montserrat) and **Fusion** (light-native, Inter) design systems
- Regenerating `variables.css` after design tokens are updated in Figma
- Onboarding a new React app that needs its theme variables populated

---

## Step 0 — Run the CLI Command

From the repo root:

```bash
python .ai
# → Select "Switch Theme — apply design-system tokens to app variables.css"
# → Select: tactical | fusion
# → Select the app folder (e.g. "web")
```

Or directly:

```bash
python .ai switch theme
```

The CLI will:
1. Parse `.ai/design-systems/web/<type>/design-token.json`
2. Generate all CSS variables (base colors, semantic, spacing, radius, shadows, typography)
3. Overwrite `apps/<name>/src/styles/variables.css`

---

## Step 1 — Verify `variables.css` Was Generated Correctly

After switching, open `src/styles/variables.css` and confirm all sections exist:

```
:root {
  /* Neutral / Primary / Secondary / Tertiary ... (base palette) */
  /* State - Warning / Info / Success / Error ... */
  /* SEMANTIC TOKENS */
  /* SPACING */
  /* BORDER RADIUS */
  /* SHADOWS */
  /* TYPOGRAPHY */
}

.dark {
  /* Dark overrides for base palette */
  /* Semantic dark overrides */
}
```

If any section is missing → re-run `python .ai switch theme`.

---

## Step 2 — Update Font in `index.html`

Each design system uses a different font family:

| Design System | Font       | Google Fonts URL |
|---------------|------------|-----------------|
| Fusion        | Inter      | `family=Inter:wght@400;500;600;700` |
| Tactical      | Montserrat | `family=Montserrat:wght@400;500;600;700` |

Check `apps/<name>/index.html` and update the `<link>` tag accordingly:

```html
<!-- Fusion (Inter) -->
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />

<!-- Tactical (Montserrat) -->
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet" />
```

Also update the `font-family` in your Tailwind config or global CSS if it's hardcoded.

---

## Step 3 — Verify Semantic Variable Mapping

The generated `variables.css` uses a **two-layer system**:

1. **Base layer** — raw palette values: `--base-primary-500`, `--base-neutral-100`, etc.
2. **Semantic layer** — role-based aliases referencing base: `--bg-primary`, `--text-color-primary`, `--primary-base`, etc.

Tailwind uses the semantic layer via `theme.css`. Do **not** use base variables directly in components — always use semantic names.

---

## Step 4 — Verify Dark Mode

Toggle dark mode (add `.dark` class to `<html>`):

```tsx
document.documentElement.classList.toggle('dark')
```

Check:
- All surfaces have correct dark backgrounds (defined in `.dark { }` block of `variables.css`)
- Text contrast is sufficient
- No element appears transparent or invisible

> **Tactical dark mode note**: The Tactical palette is dark-native — its light values in `:root` already start dark (e.g. neutral-50 = `#06080C`). The `.dark` override flips scales that need adjustment.

> **Fusion dark mode note**: Fusion uses an explicit per-shade dark value for every color. The `.dark` block only overrides shades where dark ≠ light.

---

## Step 5 — Verify `theme.css` Aliases

Open `src/styles/theme.css`. Every semantic CSS variable must have a Tailwind alias in the `@theme inline` block:

```css
@theme inline {
  --color-background: var(--bg-primary);
  --color-foreground: var(--text-color-primary);
  --color-primary: var(--primary-base);
  /* ... */
}
```

If a new semantic variable was added by the theme switcher but is missing here → add the alias.

---

## Common Fix Patterns

### Fix: font still shows old family after switch

Update the Google Fonts `<link>` in `index.html` to the correct font for the chosen design system.

### Fix: dark mode surfaces look wrong after switching from Fusion to Tactical

Tactical dark mode is inverted (neutral-50 = darkest). Check that `.dark` overrides in `variables.css` correctly flip the palette — re-run `switch theme` to regenerate.

### Fix: `variables.css` missing a color group (e.g. quaternary)

Fusion has `quaternary` and `quinary` palettes; Tactical does not. After switching to Tactical, remove references to `--quaternary-*` or `--quinary-*` from your components, or map them to the nearest Tactical equivalent.
