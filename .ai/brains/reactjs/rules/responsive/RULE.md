| Name | Description |
|------|-------------|
| responsive | Rules for mobile-first responsive layout. Every feature must work on mobile, tablet, and desktop. Write base styles for mobile, override upward with sm:, md:, lg:. Mandatory for every new page or component. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Responsive Rule (React / TypeScript)

> Every feature must work correctly on mobile, tablet, and desktop.
> Mobile-first: write base styles for mobile, override upward with `sm:`, `md:`, `lg:`.

---

> **Navigation:** [← orchestra](../orchestra.md)


## 1. Breakpoint Reference

| Prefix | Min-width | Device target |
|--------|-----------|---------------|
| *(none)* | 0px | Mobile (default) |
| `sm:` | 640px | Large mobile / small tablet |
| `md:` | 768px | Tablet |
| `lg:` | 1024px | Desktop |
| `xl:` | 1280px | Wide desktop |

---

## 2. Layout Rules

### ✅ ALLOWED

| Rule | Example |
|------|---------|
| Mobile-first column → expand on larger screens | `grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3` |
| Stack vertically on mobile, row on desktop | `flex flex-col md:flex-row` |
| Full-width on mobile, constrained on desktop | `w-full lg:max-w-4xl` |
| Sidebar hidden / collapsed on mobile | Use `SidebarProvider` + shadcn collapsible sidebar |
| Responsive padding/margin | `p-4 md:p-6 lg:p-8` |
| Responsive font size | `text-h4 md:text-h3` |
| Responsive gap | `gap-3 md:gap-5` |
| Hide element on mobile | `hidden md:block` |
| Show only on mobile | `block md:hidden` |

### ❌ NOT ALLOWED

| Rule | Reason |
|------|--------|
| ❌ Fixed pixel width for layout containers → `width: 1200px` | Overflows on small screens |
| ❌ Layout that only works on desktop (no mobile styles) | All features must be usable on mobile |
| ❌ `overflow: hidden` on `body`/`html` to fix mobile scrollbar | Breaks other pages |
| ❌ Hardcoded `height: calc(100vh - 64px)` without responsive override | Different header heights on mobile |
| ❌ Tiny tap targets < 44px on mobile | Fails touch usability |

---

## 3. Page Layout Patterns

### Standard page (sidebar + content)

```tsx
<div className="flex flex-col gap-4 p-4 md:p-6">
  <h1 className="text-h4 md:text-h3 font-semibold">Page Title</h1>
  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
    {/* cards */}
  </div>
</div>
```

### Scrollable list page

```tsx
<div className="fixed inset-0 flex justify-center overflow-hidden py-4 md:py-8">
  <div className="flex flex-col w-full max-w-2xl h-full px-4 md:px-0">
    {/* DataDisplay with infinite scroll */}
  </div>
</div>
```

### Form page

```tsx
<div className="mx-auto w-full max-w-lg px-4 py-6 md:py-10">
  <form className="grid grid-cols-1 sm:grid-cols-2 gap-4">
    {/* fields */}
  </form>
</div>
```

---

## 4. Component-Level Responsive Rules

| Component | Mobile | Tablet | Desktop |
|-----------|--------|--------|---------|
| Sidebar | Collapsed (sheet/drawer) | Collapsed or icon-only | Expanded |
| DataTable | Scroll horizontally or switch to card view | Partial columns | Full columns |
| Modals/Dialogs | Full-screen or bottom sheet | Centered, max-w-sm | Centered, max-w-md |
| Form grid | 1 column | 2 columns | 2–3 columns |
| Page header | Stack title + actions vertically | Row | Row |
| Navigation tabs | Scrollable horizontal | Normal | Normal |

---

## 5. Testing Checklist (mandatory before marking feature complete)

- [ ] Tested at 375px (iPhone SE) — no horizontal scroll, all interactive elements reachable
- [ ] Tested at 768px (iPad) — layout transitions correctly
- [ ] Tested at 1280px (Desktop) — full layout displayed as designed
- [ ] Sidebar collapses on mobile without breaking content area
- [ ] All forms usable on mobile (inputs not too small, keyboard doesn't cover submit)
- [ ] Tables/lists scroll or reflow correctly on small screens
- [ ] No content clipped or overflowing viewport horizontally
- [ ] Touch targets ≥ 44×44px on all interactive elements
