| Name | Description |
|------|-------------|
| modules | Rules for building reusable systems in src/modules/ — self-contained UI with own store and fetch logic, reusable across 2+ features. Load when creating or extending anything in src/modules/. |

> **Navigation:** [← orchestra](../orchestra.md)

---

## What belongs in `src/modules/`

A module is a **self-contained reusable system** that:
- Has its own Zustand store
- Has its own fetch/business logic
- Is used by 2+ features or pages
- Is NOT a pure UI primitive

Do NOT put here: page-specific logic, single-use components, shadcn primitives.

---

## Available Modules

### `modules/data-display/`

General-purpose data rendering system. Supports:
- **Paginated table** mode — server-side pagination with page/size controls
- **Infinite scroll** mode — append-on-scroll via IntersectionObserver sentinel
- Inline row actions (edit, delete with confirm dialog)

#### Public API (import from barrel)

```ts
import {
  DataDisplay,    // root orchestrator component
  DataTable,      // table renderer — use inside DataDisplay
  DataList,       // list/card renderer — use inside DataDisplay
  RowActions,     // edit/delete dropdown — use as column cell
  useDataDisplayStore,  // Zustand store — read data, loading, pagination
  useDataDisplay,       // hook — fetchAll, deleteById, changePage, changeSize
} from '@/modules/data-display'
```

#### Internal Structure

```
modules/data-display/
├── DataDisplay.tsx          ← root component (PaginatedDisplay | InfiniteDisplay)
├── RowActions.tsx           ← edit/delete dropdown cell
├── parts/
│   ├── DataTable.tsx        ← tanstack/react-table renderer
│   └── DataList.tsx         ← scrollable list / infinite scroll container
├── hooks/
│   ├── useDataDisplay.ts    ← fetch, delete, changePage, changeSize
│   └── useInfiniteScroll.ts ← infinite scroll fetch logic
├── store/
│   └── useDataDisplayStore.ts ← Zustand store (data, loading, pagination)
└── index.ts                 ← barrel export — ONLY import from here
```

#### Rules

- **Always import from `@/modules/data-display`** — never from internal paths
- One `DataDisplay` instance per page — the store is module-singleton
- `DataTable` and `DataList` must be rendered as `children` of `DataDisplay`
- `RowActions` is used as a `ColumnDef` cell — not standalone
- Do not access `useDataDisplayStore` directly in feature code — use `useDataDisplay` hook

---

## Adding a New Module

When building a new module:

1. Create folder: `src/modules/{name}/`
2. Required files:
   - `{Name}.tsx` — root component (if UI exists)
   - `store/use{Name}Store.ts` — Zustand store
   - `hooks/use{Name}.ts` — logic hook
   - `index.ts` — barrel export
3. Update this file (`modules.md`) — add entry under "Available Modules"
4. Update `orchestra.md` — add entry to the Quick Map table
