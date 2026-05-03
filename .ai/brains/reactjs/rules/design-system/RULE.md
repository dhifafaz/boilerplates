| Name | Description |
|------|-------------|
| design-system | Rules for font loading, color tokens, CSS variable definition, and overall design consistency. Always load when generating or reviewing any UI code. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Design System Rule (React / TypeScript)

> Covers: font loading, color tokens, CSS variable definition, and overall design consistency.
> Always read this when generating or reviewing any UI code.

---

> **Navigation:** [← orchestra](../orchestra.md)


## 0. Design Token Source of Truth

**Primary source:** `./design/tokens-web.json` at the project root.

- All color, typography, spacing, radius, and shadow values **must** originate from `./design/tokens-web.json`
- `variables.css` is the **CSS implementation layer** — it translates token values into CSS variables
- `theme.css` (`@theme inline`) is the **Tailwind mapping layer** — it maps CSS variables to Tailwind utility classes
- If a token is missing from `variables.css`, add it there (derived from `tokens-web.json`) — do NOT hardcode the value

```
./design/tokens-web.json   ← CANONICAL source (read this first)
       ↓ implemented as
src/styles/variables.css   ← CSS variables (:root and .dark)
       ↓ aliased into
src/styles/theme.css        ← @theme inline { --color-* }
       ↓ used as
Tailwind utility classes    ← bg-primary-500, text-foreground, etc.
```

> For mobile: `./design/tokens-mobile.json` is the equivalent source for Flutter.

---

## 1. Font

### ✅ ALLOWED

| Rule | Reason |
|------|--------|
| Load Inter font via Google Fonts `<link>` tag in `index.html` | Font must be available before first paint |
| Use `preconnect` for `fonts.googleapis.com` and `fonts.gstatic.com` | Reduces font load latency |
| Reference font only via CSS variable `--font-sans` or Tailwind class `font-sans` | Single source of truth |
| Weights to load: `400;500;600;700` | Covers all text variants in the design system |

### ❌ NOT ALLOWED

| Rule | Reason |
|------|--------|
| ❌ Inline `font-family` style in components | Bypasses the design system font variable |
| ❌ Importing font from `npm` package instead of Google Fonts CDN | Creates bundle bloat; CDN has better caching |
| ❌ Omitting the `<link>` tag in `index.html` | Font fallback to system-ui looks wrong and inconsistent |
| ❌ Using any font other than Inter without explicit design approval | Inter is the project standard |

### 💡 Required snippet in `index.html`

```html
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet" />
```

---

## 2. Color Tokens

### ✅ ALLOWED

| Rule | Reason |
|------|--------|
| Use Tailwind utility classes mapped to tokens: `bg-primary-500`, `text-foreground`, `border-border` | Tokens defined in `theme.css` → `variables.css` |
| Use semantic classes for surfaces: `bg-background`, `bg-card`, `bg-muted` | Switch automatically between light/dark via CSS variable swap |
| Use palette classes for brand/state: `bg-primary-*`, `text-error-*`, `bg-warning-50` | Full scale available from 50–900 |

### ❌ NOT ALLOWED

| Rule | Reason |
|------|--------|
| ❌ Hardcoded hex in className or style → `bg-[#0d5eba]`, `color: '#5b5d63'` | Breaks dark mode; not maintainable |
| ❌ Tailwind default palette → `blue-500`, `gray-200`, `red-400` | Must use Fusion token palette instead |
| ❌ Adding new CSS variables locally inside a component file | New tokens belong in `variables.css` only |

---

## 3. CSS Variable Completeness

Every UI component group that uses semantic CSS variables **must** have those variables defined in `variables.css` (both `:root` light and `.dark` blocks).

### Known required variable groups

| Component | Variables required |
|-----------|--------------------|
| Sidebar (shadcn) | `--sidebar`, `--sidebar-foreground`, `--sidebar-primary`, `--sidebar-primary-foreground`, `--sidebar-accent`, `--sidebar-accent-foreground`, `--sidebar-border`, `--sidebar-ring` |
| shadcn base | `--background`, `--foreground`, `--card`, `--popover`, `--primary`, `--secondary`, `--muted`, `--accent`, `--destructive`, `--border`, `--input`, `--ring` |
| Radius | `--radius-sm`, `--radius-md`, `--radius-lg`, `--radius-xl`, `--radius-2xl`, `--radius-3xl` |

### ✅ Checklist before shipping any new component using CSS variables

- [ ] All `--var-name` references exist in `:root` block of `variables.css`
- [ ] All `--var-name` references exist in `.dark` block of `variables.css`
- [ ] All variables are aliased in `@theme inline` block of `theme.css` as `--color-*`
- [ ] No component renders transparent / invisible in light or dark mode

---

## 4. Typography Scale

| Tailwind class | Pixel size | Use for |
|----------------|-----------|---------|
| `text-display` | 60px | Hero titles |
| `text-h1` | 44px | Page headings |
| `text-h2` | 36px | Section headings |
| `text-h3` | 28px | Card / panel titles |
| `text-h4` | 24px | Sub-section titles |
| `text-h5` | 20px | Component headings |
| `text-h6` | 18px | Small headings |
| `text-p16` | 16px | Body text (large) |
| `text-p14` | 14px | Body text (default) |
| `text-p12` | 12px | Captions, labels |

### ❌ NOT ALLOWED

- ❌ `text-[14px]`, `text-[16px]` — use `text-p14`, `text-p16`
- ❌ `text-sm`, `text-base` — use the token scale above
- ❌ Inline `font-size` style

---

## 5. Spacing & Border Radius

- Spacing unit: `1 unit = 4px` at 14px base → use `p-1` through `p-10` (no arbitrary values)
- Border radius: use `rounded-sm` / `rounded-md` / `rounded-lg` / `rounded-xl` / `rounded-2xl` / `rounded-3xl` / `rounded-full` only

---

## ✅ Pre-Submission Verification Checklist

- [ ] Design tokens sourced from `./design/tokens-web.json` — no invented values
- [ ] `index.html` has Inter Google Fonts `<link>` tags with preconnect
- [ ] Zero hardcoded hex colors in components
- [ ] No Tailwind default palette classes (`blue-*`, `gray-*`, etc.)
- [ ] All CSS variables referenced in components exist in `variables.css` `:root` AND `.dark`
- [ ] Typography uses token classes (`text-h*`, `text-p*`) — no `text-sm`/`text-base`/`text-[px]`
- [ ] Spacing uses token scale — no arbitrary `p-[16px]` values
- [ ] Dark mode renders correctly (no transparent or invisible elements)
