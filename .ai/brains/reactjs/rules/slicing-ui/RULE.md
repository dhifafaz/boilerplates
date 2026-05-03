| Name | Description |
|------|-------------|
| slicing-ui | Defines what is allowed and forbidden when translating Figma designs into React components. Enforces the Fusion Design System token chain, atomic design hierarchy, and token conflict resolution for the apps/ directory. |

> **Navigation:** [← orchestra](../orchestra.md)

---

---

## Rule: Slicing UI

### Allowed

#### Styling Priority Order

Apply styles in this exact priority — do not skip:

```
1. Tailwind CSS classes      ← always try first
2. styled-components         ← only when Tailwind cannot handle it
3. ❌ Inline styles          ← FORBIDDEN (see exception below)
```

#### Token Usage

| #   | Rule                                                                                                                  |
| --- | --------------------------------------------------------------------------------------------------------------------- |
| ✅  | Use Tailwind utility classes that map to design tokens (e.g. `bg-primary-500`, `text-h4`, `rounded-lg`, `p-4`)        |
| ✅  | Use semantic token classes for surface, text, and border (e.g. `bg-background`, `text-foreground`, `border-border`)   |
| ✅  | Use palette scale classes for brand and state colors (e.g. `bg-primary-500`, `text-error-500`, `bg-warning-50`)       |
| ✅  | Use `cn()` from `@/lib/utils` for conditional and merged class names                                                  |
| ✅  | Use the `.dark {}` override mechanism already defined in `variables.css` — do not fork dark mode styles per-component |

#### styled-components (Fallback Only)

Use `styled-components` **only** when Tailwind cannot handle the style:

| ✅ Use when…                                      | ❌ Do NOT use when…                      |
| ------------------------------------------------- | ---------------------------------------- |
| Complex `@keyframes` animations                   | Basic layout, color, spacing             |
| `clip-path`, `mask`, `filter` with dynamic values | Conditional classes (use `cn()` instead) |
| `::before` / `::after` with dynamic content       | Static styles Tailwind covers            |
| Third-party overrides requiring CSS specificity   | Anything expressible with Tailwind       |

Rules when using `styled-components`:

- Place at the **bottom** of the file or in a co-located `*.styles.ts` file
- Name descriptively: `StyledCard`, `AnimatedBar`, `OverlayBackdrop`
- Never use `style={{}}` prop on styled-components

#### Atomic Design Structure

| #   | Rule                                                                                                     |
| --- | -------------------------------------------------------------------------------------------------------- |
| ✅  | **MANDATORY:** Check `src/components/ui/` for existing atoms before creating any new component           |
| ✅  | Place atoms in `components/ui/` — single primitive, no composed children, no domain logic                |
| ✅  | Place molecules in `components/common/` — two or more atoms, reusable cross-feature, no direct API calls |
| ✅  | Place organisms in `modules/{feature}/` — feature-scoped, may hold own store + state + fetch logic       |
| ✅  | Place layout shells in `components/layouts/` — `AppLayout`, `AppSidebar`, `AppHeader`, `AppFooter`       |
| ✅  | Place pages in `pages/` — only level allowed to own data fetching; named `{Name}Page.tsx`                |
| ✅  | Accept a `className?: string` prop on every component and forward it via `cn()` for composability        |
| ✅  | Import direction is one-way only: `pages → modules → common → ui`                                        |

#### Token Conflict Resolution (inside `apps/`)

| #   | Rule                                                                                                       |
| --- | ---------------------------------------------------------------------------------------------------------- |
| ✅  | When a divergent value is found in `apps/`, identify the correct token from `variables.css` and replace it |
| ✅  | Use the token quick-reference table in `SKILL.md` to resolve common hex → class mappings                   |
| ✅  | After replacement, verify the visual result matches the original design intent                             |

---

### Forbidden

#### Hard-Coded Values

| #   | Rule                                                                                                                                  |
| --- | ------------------------------------------------------------------------------------------------------------------------------------- |
| ❌  | Do not use raw hex colors — never `bg-[#0d5eba]` or `style={{ color: '#5b5d63' }}`                                                    |
| ❌  | Do not use arbitrary Tailwind pixel values when a token covers the case — never `text-[14px]`, `p-[16px]`, `rounded-[8px]`            |
| ❌  | Do not use arbitrary rem values when a spacing or typography token exists                                                             |
| ❌  | Do not use Tailwind's built-in default color palette (`blue-500`, `red-400`, `gray-200`, etc.) — use the Fusion token palette instead |
| ❌  | Do not add new CSS variables to `variables.css` without a corresponding entry in `design/tokens-web.json`                             |
| ❌  | Do not override `--base-*` CSS variables inside component files or style blocks                                                       |

#### Atomic Design Violations

| #   | Rule                                                                                                       |
| --- | ---------------------------------------------------------------------------------------------------------- |
| ❌  | Do not make API calls inside atoms or molecules — data fetching belongs in organisms (`modules/`) or pages |
| ❌  | Do not build an organism inside a `pages/` file inline — extract it to `modules/{feature}/`                |
| ❌  | Do not skip levels — a molecule must not directly compose organisms                                        |
| ❌  | Do not place layout grid code inside an organism — layout belongs in `components/layouts/`                 |
| ❌  | Atoms must NOT import from `components/common/` or `modules/`                                              |
| ❌  | Molecules must NOT import from `modules/`                                                                  |
| ❌  | Do not use raw `<button>`, `<input>`, `<span>` in molecules/organisms if an atom exists for it             |

#### Styling Anti-Patterns

| #   | Rule                                                                                                  |
| --- | ----------------------------------------------------------------------------------------------------- |
| ❌  | **`style={{...}}` is FORBIDDEN** — no inline styles, no exceptions; use Tailwind or styled-components |
| ❌  | Do not use `styled-components` for anything Tailwind can handle                                       |
| ❌  | Do not use `@apply` inside component files — only allowed in `components.css` via `@utility`          |
| ❌  | Do not write inline `<style>` blocks inside React components                                          |
| ❌  | Do not add custom Tailwind classes that duplicate an existing token alias                             |
| ❌  | Do not use `!important` anywhere in component styles                                                  |
| ❌  | Do not create a separate dark mode class per component — use the global `.dark {}` cascade            |

#### Token Conflict Resolution Violations

| #   | Rule                                                                                                          |
| --- | ------------------------------------------------------------------------------------------------------------- |
| ❌  | Do not leave arbitrary values in `apps/` components even if they "look correct" — if there is a token, use it |
| ❌  | Do not introduce a new token value in `apps/` that was not scaffolded from the template's `variables.css`     |
| ❌  | Do not resolve a conflict by adding a new CSS variable locally — fix it at the Tailwind class level           |

---

### Verification

Code is considered complete when **all** of the following are true:

#### Token Compliance

- [ ] Every color in the component maps to a token class or CSS variable — zero raw hex values
- [ ] Every spacing value maps to a token spacing step (p-1, p-2, p-3, p-4, p-5, p-6, p-8, p-10)
- [ ] Every font size maps to a token text class (`text-display`, `text-h1`–`text-h6`, `text-p16`, `text-p14`, `text-p12`)
- [ ] Every border radius maps to a token radius class (`rounded-sm`, `rounded-md`, `rounded-lg`, `rounded-xl`, `rounded-2xl`, `rounded-3xl`, `rounded-full`)
- [ ] No Tailwind default palette classes are used (`blue-*`, `red-*`, `gray-*`, etc.)

#### Atomic Design

- [ ] Checked `src/components/ui/` for existing atoms before building — reused or created new atom if missing
- [ ] The component is placed in the correct atomic folder: `ui/` → `common/` → `modules/{feature}/` → `pages/`
- [ ] Atoms and molecules contain no API calls
- [ ] Organisms (`modules/{feature}/`) own state and fetch logic, not pages inline
- [ ] Pages own top-level data fetching and pass data down to organisms as props
- [ ] Every component exports a `className?: string` prop forwarded through `cn()`
- [ ] No upward imports — `ui` does not import from `common` or `modules`

#### Dark Mode

- [ ] No per-component dark mode class is introduced
- [ ] All color tokens switch correctly under `.dark` without additional overrides

#### Token Conflict Resolution (`apps/`)

- [ ] No arbitrary Tailwind values (`[...]`) remain in components where a token exists
- [ ] No hardcoded hex or px values remain in `style={{}}` where a token covers the case
- [ ] All replacements have been visually verified against the design

#### Styling

- [ ] No `style={{...}}` anywhere in the component — zero inline styles
- [ ] Tailwind used for all standard styling (layout, color, spacing, typography, states, responsive)
- [ ] `styled-components` used only where Tailwind falls short (complex animation, pseudo-elements, dynamic CSS-only features)
- [ ] All colors from design tokens — no hardcoded hex (`bg-[#...]` or `style={{ color: '...' }}`)
- [ ] Responsive breakpoints applied where needed (`sm:`, `md:`, `lg:`, `xl:`)
- [ ] If `styled-components` used: placed at bottom of file or in `*.styles.ts`, named descriptively

#### General

- [ ] TypeScript reports zero errors (`tsc --noEmit`) in all sliced component files
- [ ] `cn()` is used for all conditional or merged className expressions
- [ ] No `!important` appears anywhere in the component tree
