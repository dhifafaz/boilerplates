| Name | Description |
|------|-------------|
| slicing-ui | End-to-end workflow for translating Figma designs into React components. Covers the token chain (JSON -> CSS vars -> Tailwind -> JSX), atomic design hierarchy, styling with Tailwind/styled-components, and token conflict resolution. |

> **Navigation:** [← orchestra](../orchestra.md)

---

## Skill: Slicing UI

### Overview

Slicing UI means converting a Figma design into React + Tailwind code while staying in sync with the Fusion Design System token chain. The token chain is:

```
design/tokens-web.json          ← source of truth (Figma export)
    ↓
src/styles/variables.css        ← CSS custom properties (--base-*, --primary-*, etc.)
    ↓
src/styles/theme.css            ← Tailwind v4 @theme (--color-*, --text-*, --radius-*)
    ↓
Tailwind utility classes        ← bg-primary-500, text-h4, rounded-lg, p-4, …
    ↓
React component JSX             ← className="…"
```

Every visual value in a component must trace back to a token at the top of this chain. Hard-coded hex, px, or rem values are only acceptable when **no token covers the case**.

The component hierarchy follows **Atomic Design**:

| Level | Folder | Examples from Design System |
|-------|--------|-----------------------------|
| Atoms | `components/ui/` | Button, Input, Badge, Avatar, Checkbox, Switch, Tooltip |
| Molecules | `components/common/` | RadioGroup, Alert, Breadcrumb, Pagination, Stepper, Upload |
| Organisms | `modules/{feature}/` | DataTable, Sidebar, Header, Dialog, Form, Calendar, Chart |
| Layout shells | `components/layouts/` | AppLayout, AppSidebar, AppHeader, AppFooter |
| Pages | `pages/` | Full route-level views assembled from organisms + molecules |

**Import direction (one-way only):** `pages → modules → common → ui`

---

### When to Use

| Situation | Action |
|-----------|--------|
| Implementing a new component from Figma | Follow full token chain — JSON → CSS var → Tailwind class |
| Adding a style not covered by any Tailwind alias | Check `variables.css` first; use the CSS var directly if it exists |
| Working inside `apps/` and a color / spacing diverges from the template | Replace divergent value back to the CSS variable from `variables.css` |
| Choosing which folder to place a new component | Match the atomic level from the table above |
| A design uses a color outside the defined palette | Map to the nearest semantic token; never add a raw hex |
| Dark mode styling is needed | Do not fork styles — rely on `.dark {}` overrides in `variables.css` |

---

### How to Use

#### Step 1 — Map Every Property to Its Token

Before writing a single `className`, identify the token that covers each visual property:

| Property | Token (tokens-web.json) | CSS variable | Tailwind class |
|----------|-------------------------|--------------|----------------|
| Brand blue fill | `base.primary.500` | `var(--primary-base)` | `bg-primary-500` |
| Surface background | `semantic.background.primary` | `var(--bg-primary)` | `bg-background` |
| Body text color | `semantic.font.primary` | `var(--text-color-primary)` | `text-foreground` |
| Secondary text | `semantic.font.secondary` | `var(--text-color-secondary)` | `text-neutral-600` |
| Placeholder text | `semantic.font.placeholder` | `var(--text-color-placeholder)` | `text-neutral-500` |
| Error state color | `semantic.state.error.base` | `var(--error-base)` | `text-error-500` / `bg-error-500` |
| Success state color | `semantic.state.success.base` | `var(--success-base)` | `text-success-500` |
| Warning state color | `semantic.state.warning.base` | `var(--warning-base)` | `text-warning-500` |
| Card background | — | `var(--card)` | `bg-card` |
| Border line | `semantic.border.primary` | `var(--border-primary)` | `border-border` |
| Spacing 4px | `spacing.1` | `var(--space-1)` | `p-1` / `gap-1` |
| Spacing 8px | `spacing.2` | `var(--space-2)` | `p-2` / `gap-2` |
| Spacing 16px | `spacing.4` | `var(--space-4)` | `p-4` / `gap-4` |
| Spacing 24px | `spacing.6` | `var(--space-6)` | `p-6` / `gap-6` |
| Border radius 4px | `borderRadius.sm` | `var(--radius-sm)` | `rounded-sm` |
| Border radius 8px | `borderRadius.lg` | `var(--radius-lg)` | `rounded-lg` |
| Border radius 12px | `borderRadius.2xl` | `var(--radius-2xl)` | `rounded-2xl` |
| Pill / full round | `borderRadius.full` | `var(--radius-full)` | `rounded-full` |
| Display text 60px | `textStyle.Display` | `var(--text-display)` | `text-display` |
| Heading H4 24px | `textStyle.Heading/H4` | `var(--text-h4)` | `text-h4` |
| Body 14px | `textStyle.Body/Medium` | `var(--text-p14)` | `text-p14` |
| Body small 12px | `textStyle.Body/Small` | `var(--text-p12)` | `text-p12` |
| Font semibold | — | `var(--font-weight-semibold)` | `font-semibold` |

---

#### Step 2 — Atom

Atoms live in `components/ui/` and map to a single shadcn/ui primitive. Style only with tokens.

**Before creating a new atom — check first:**

```bash
ls src/components/ui/
```

If a similar atom exists → reuse or extend via props. Only create if none exists.

**Atom naming reference:**

| UI Element | File Name |
|-----------|-----------|
| Button | `Button.tsx` |
| Text input | `Input.tsx` |
| Textarea | `Textarea.tsx` |
| Checkbox | `Checkbox.tsx` |
| Radio | `RadioButton.tsx` |
| Toggle/Switch | `Switch.tsx` |
| Badge/Tag | `Badge.tsx` |
| Avatar | `Avatar.tsx` |
| Icon | `Icon.tsx` |
| Spinner/Loader | `Spinner.tsx` |
| Tooltip | `Tooltip.tsx` |
| Separator/Divider | `Separator.tsx` |
| Label | `Label.tsx` |
| Select/Dropdown | `Select.tsx` |

**Atom template:**

```tsx
// components/ui/{ComponentName}.tsx
import { cn } from '@/lib/utils';

interface {ComponentName}Props {
  // define props here
  className?: string; // always allow className override
}

export const {ComponentName} = ({ className, ...props }: {ComponentName}Props) => {
  return (
    <element className={cn('base-token-classes', className)} {...props} />
  );
};
```

**Export checklist:**
- Named export (not default)
- `className?: string` prop accepted and forwarded via `cn()`
- No business logic, no API calls, no state management
- No imports from `components/common/` or `modules/`

**Example:**

```tsx
// components/ui/status-badge.tsx
import { cn } from '@/lib/utils';

type Status = 'success' | 'error' | 'warning' | 'info';

const statusMap: Record<Status, string> = {
  success: 'bg-success-50 text-success-500',
  error:   'bg-error-50 text-error-500',
  warning: 'bg-warning-50 text-warning-500',
  info:    'bg-info-50 text-info-500',
};

interface StatusBadgeProps {
  status: Status;
  label: string;
  className?: string;
}

export function StatusBadge({ status, label, className }: StatusBadgeProps) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1 rounded-full px-2 py-1',
        'text-p12 font-medium',
        statusMap[status],
        className
      )}
    >
      {label}
    </span>
  );
}
```

---

#### Step 3 — Molecule

Molecules live in `components/common/` — reusable across the whole app, no domain logic, no API calls. Composed of atoms only — never import from `modules/`.

```tsx
// components/common/form-field-group.tsx
import { Label } from '@/components/ui/label';
import { Input } from '@/components/ui/input';
import { cn } from '@/lib/utils';

interface FormFieldGroupProps {
  id: string;
  label: string;
  placeholder?: string;
  error?: string;
  className?: string;
}

export function FormFieldGroup({ id, label, placeholder, error, className }: FormFieldGroupProps) {
  return (
    <div className={cn('flex flex-col gap-1-5', className)}>
      <Label htmlFor={id} className="text-p14 font-medium text-foreground">
        {label}
      </Label>
      <Input
        id={id}
        placeholder={placeholder}
        className={cn(error && 'border-error-500 focus-visible:ring-error-500')}
      />
      {error && <p className="text-p12 text-error-500">{error}</p>}
    </div>
  );
}
```

---

#### Step 4 — Organism

Organisms live in `modules/{feature}/` — feature-scoped, may hold own store + state + fetch logic. They compose molecules and atoms.

```tsx
// modules/product/ProductCard.tsx
import { Button } from '@/components/ui/button';
import { StatusBadge } from '@/components/ui/status-badge';
import { cn } from '@/lib/utils';

interface ProductCardProps {
  name: string;
  price: number;
  stock: number;
  imageUrl: string;
  onAddToCart: () => void;
  className?: string;
}

export function ProductCard({ name, price, stock, imageUrl, onAddToCart, className }: ProductCardProps) {
  const isLowStock  = stock > 0 && stock <= 5;
  const isOutOfStock = stock === 0;

  return (
    <div
      className={cn(
        'flex flex-col rounded-2xl border border-border bg-card p-4 gap-3',
        className
      )}
    >
      <img src={imageUrl} alt={name} className="w-full rounded-lg aspect-square object-cover" />

      <div className="flex flex-col gap-1">
        <p className="text-p14 font-semibold text-foreground line-clamp-2">{name}</p>
        <p className="text-h6 font-bold text-primary-500">
          Rp {price.toLocaleString('id-ID')}
        </p>
      </div>

      {isLowStock   && <StatusBadge status="warning" label={`Only ${stock} left`} />}
      {isOutOfStock && <StatusBadge status="error"   label="Out of stock" />}

      <Button onClick={onAddToCart} disabled={isOutOfStock} className="w-full">
        Add to Cart
      </Button>
    </div>
  );
}
```

---

#### Step 5 — Layout Shell

Layout shells live in `components/layouts/` and define the app shell structure. They accept `React.ReactNode` props, not data props.

```tsx
// components/layouts/DashboardLayout.tsx
interface DashboardLayoutProps {
  sidebar:  React.ReactNode;
  header:   React.ReactNode;
  children: React.ReactNode;
}

export function DashboardLayout({ sidebar, header, children }: DashboardLayoutProps) {
  return (
    <div className="flex h-screen w-full bg-background">
      <aside className="hidden md:flex w-60 flex-col border-r border-border bg-card shrink-0">
        {sidebar}
      </aside>

      <div className="flex flex-col flex-1 overflow-hidden">
        <header className="h-14 shrink-0 border-b border-border bg-card flex items-center px-6">
          {header}
        </header>
        <main className="flex-1 overflow-y-auto p-6 scrollbar-thin">
          {children}
        </main>
      </div>
    </div>
  );
}
```

---

#### Step 6 — Page

Pages live in `pages/` and are the only level that owns data fetching. They assemble layout shells and organisms, passing data down as props.

```tsx
// pages/products/ProductListPage.tsx
import { DashboardLayout } from '@/components/layouts/DashboardLayout';
import { AppSidebar }       from '@/components/layouts/AppSidebar';
import { AppHeader }        from '@/components/layouts/AppHeader';
import { ProductCard }      from '@/modules/product/ProductCard';

export default function ProductListPage() {
  const products = useProducts(); // data fetching at page level only

  return (
    <DashboardLayout
      sidebar={<AppSidebar />}
      header={<AppHeader title="Products" />}
    >
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
        {products.map((p) => (
          <ProductCard
            key={p.id}
            name={p.name}
            price={p.price}
            stock={p.stock}
            imageUrl={p.imageUrl}
            onAddToCart={() => addToCart(p.id)}
          />
        ))}
      </div>
    </DashboardLayout>
  );
}
```

---

#### Step 7 — Token Conflict Resolution (inside `apps/`)

When the template is scaffolded into `apps/`, `src/styles/variables.css` is the **authoritative source**. Any value inside `apps/` that diverges from these variables must be replaced back to the correct CSS variable or Tailwind class.

**Detect conflicts — patterns to look for:**

```tsx
// ❌ hardcoded hex color
className="bg-[#0d5eba]"
style={{ color: '#5b5d63' }}

// ❌ hardcoded pixel value
className="p-[18px] text-[15px] rounded-[8px]"

// ❌ Tailwind arbitrary value that shadows a token
className="text-[14px]"     // token exists: text-p14
className="rounded-[8px]"   // token exists: rounded-lg
className="gap-[16px]"      // token exists: gap-4
```

**Fix — replace with the token equivalent:**

```tsx
// ✅ semantic or palette token class
className="bg-primary-500"    // replaces bg-[#0d5eba]
className="text-neutral-600"  // replaces style={{ color: '#5b5d63' }}
className="p-4 text-p14 rounded-lg gap-4"  // replaces arbitrary values

// ✅ CSS variable fallback when no Tailwind alias exists
style={{ boxShadow: '0 2px 8px 0 rgba(51,51,51,0.10)' }}  // shadow-sm token
```

**Token→class quick reference for conflict resolution:**

| What you found | Replace with |
|----------------|-------------|
| `#0d5eba` / `#3d7ec8` | `text-primary-500` / `bg-primary-500` |
| `#ff6f00` | `bg-secondary-500` |
| `#16a085` | `bg-tertiary-500` |
| `#d12727` | `text-error-500` / `bg-error-500` |
| `#167c30` | `text-success-500` |
| `#ffaf05` | `text-warning-500` |
| `#f5f7fa` | `bg-neutral-100` / `bg-secondary` |
| `#e6e9f0` | `border-border` / `border-neutral-200` |
| `14px` font | `text-p14` |
| `12px` font | `text-p12` |
| `16px` font | `text-p16` |
| `rounded-[4px]` | `rounded-sm` |
| `rounded-[6px]` | `rounded-md` / `rounded` |
| `rounded-[8px]` | `rounded-lg` |
| `rounded-[12px]` | `rounded-2xl` |
| `p-[16px]` / `m-[16px]` | `p-4` / `m-4` |
| `gap-[8px]` | `gap-2` |
| `gap-[24px]` | `gap-6` |

---

## Styling Workflow

### Decision Tree

```
Need to style something?
  │
  ├─ Can Tailwind handle it? ──────── YES → Use Tailwind className
  │                                   NO ↓
  ├─ Is it complex/dynamic/CSS-only? ─ YES → Use styled-components
  │
  └─ Inline style? ───────────────── NEVER
```

### Tailwind Patterns

**Layout:**

```tsx
<div className="flex items-center justify-between gap-4">
<div className="grid grid-cols-3 gap-6">
<div className="flex flex-col space-y-2">
```

**Conditional classes — always use `cn()`:**

```tsx
import { cn } from '@/lib/utils';

<button
  className={cn(
    'rounded-md px-4 py-2 text-sm font-medium transition-colors',
    isActive && 'bg-primary text-primary-foreground',
    isDisabled && 'cursor-not-allowed opacity-50',
    className
  )}
/>
```

Never concatenate class strings with template literals — use `cn()`.

**Responsive:**

```tsx
<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3">
<p className="text-sm md:text-base lg:text-lg">
```

**Dark mode (via CSS variable tokens — auto-switch, no per-component override):**

```tsx
<div className="bg-background text-foreground border-border">
<button className="bg-primary text-primary-foreground hover:bg-primary/90">
```

---

### styled-components Patterns

Use **only** when Tailwind cannot handle the style:
- Custom `@keyframes` animations
- `clip-path`, `mask`, `filter` with dynamic values
- `::before` / `::after` pseudo-elements with dynamic content
- Third-party component overrides requiring CSS specificity

**File organization:**

Option A — co-located (small components): place at bottom of `ComponentName.tsx`

Option B — separate file (larger components):
```
src/modules/chart/
├── ComplexChart.tsx
└── ComplexChart.styles.ts
```

**Pattern:**

```tsx
// ComplexChart.styles.ts
import styled from 'styled-components';

export const ChartContainer = styled.div<{ height: number }>`
  position: relative;
  height: ${({ height }) => height}px;

  &::after {
    content: '';
    position: absolute;
    bottom: 0; left: 0; right: 0;
    height: 1px;
    background: var(--border);
  }
`;

export const AnimatedFill = styled.div<{ percent: number }>`
  width: ${({ percent }) => percent}%;
  transition: width 0.8s cubic-bezier(0.4, 0, 0.2, 1);

  @keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
  }
`;
```

**styled-components DO NOT:**

```tsx
// ❌ Don't use for things Tailwind can do
const RedText = styled.p`color: red; font-size: 14px;`;
// ✅ Use Tailwind instead
<p className="text-error-500 text-p14">

// ❌ Don't use inline style prop on styled-components
<StyledDiv style={{ color: 'red' }} />
```
