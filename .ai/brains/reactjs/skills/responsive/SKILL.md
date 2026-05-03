| Name | Description |
|------|-------------|
| responsive | Step-by-step guide to implement responsive layouts for every feature. Covers mobile-first approach, breakpoints, layout patterns, and responsive component patterns. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Responsive Skill (React / TypeScript)

> Step-by-step guide to implement responsive layouts for every feature.

---

> **Navigation:** [← orchestra](../orchestra.md)


## Step 1 — Identify Layout Pattern

Determine what layout the feature needs:

| Feature type | Base pattern |
|-------------|-------------|
| List / feed | Single column → 2–3 col grid on larger screens |
| Form | Single column → 2-col grid on `sm:` |
| Dashboard | Stacked cards → responsive grid |
| Detail page | Full width → max-width constrained on desktop |
| Data table | Horizontal scroll on mobile, full table on desktop |

---

## Step 2 — Write Mobile-First

Start with the smallest screen. Add responsive overrides upward.

```tsx
// ✅ Mobile-first grid
<div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">

// ✅ Mobile-first flex direction
<div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">

// ✅ Mobile-first padding
<div className="px-4 py-4 md:px-6 md:py-6 lg:px-8">

// ✅ Show/hide
<div className="hidden md:block">  {/* desktop only */}
<div className="block md:hidden">  {/* mobile only */}
```

---

## Step 3 — Page-Level Container

Every page should have a responsive container:

```tsx
// Standard content page
<div className="mx-auto w-full max-w-screen-xl px-4 md:px-6 lg:px-8 py-6">
  {children}
</div>

// Narrow form/detail page
<div className="mx-auto w-full max-w-2xl px-4 py-6 md:py-10">
  {children}
</div>

// Full-bleed dashboard
<div className="flex flex-col gap-6 p-4 md:p-6 lg:p-8">
  {children}
</div>
```

---

## Step 4 — Responsive Typography

```tsx
<h1 className="text-h4 md:text-h3 lg:text-h2 font-bold">Title</h1>
<p className="text-p12 md:text-p14">Description</p>
```

---

## Step 5 — Responsive Forms

```tsx
<form className="grid grid-cols-1 sm:grid-cols-2 gap-4">
  <FormField name="firstName" ... />
  <FormField name="lastName" ... />
  <FormField name="notes" className="sm:col-span-2" ... />  {/* full width */}
</form>
```

---

## Step 6 — Responsive Data Table

When DataTable is too wide for mobile, wrap in a scrollable container:

```tsx
<div className="w-full overflow-x-auto rounded-lg border">
  <DataTable columns={columns} data={data} />
</div>
```

Or switch to card/list view on mobile:

```tsx
<div className="hidden md:block">
  <DataTable columns={columns} data={data} />
</div>
<div className="block md:hidden">
  <DataList>{data.map(row => <MobileCard key={row.id} row={row} />)}</DataList>
</div>
```

---

## Step 7 — Test

Open browser DevTools → toggle device toolbar. Check:

| Viewport | Key checks |
|----------|-----------|
| 375px | No horizontal scroll; text readable; buttons ≥ 44px |
| 768px | Layout transitions look correct |
| 1280px | Full desktop layout as designed |

Use `Tailwind CSS IntelliSense` in VS Code to preview class effects.

---

## Common Responsive Patterns

### Page header with actions

```tsx
<div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between mb-6">
  <h1 className="text-h4 font-semibold">Page Title</h1>
  <Button size="sm">Add New</Button>
</div>
```

### Stats/metric cards

```tsx
<div className="grid grid-cols-2 md:grid-cols-4 gap-4">
  <MetricCard label="Total" value="128" />
  <MetricCard label="Active" value="42" />
  {/* ... */}
</div>
```

### Modal/Dialog sizing

```tsx
<DialogContent className="w-full max-w-sm sm:max-w-md">
```
