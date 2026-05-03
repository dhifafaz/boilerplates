| Name | Description |
|------|-------------|
| data-display | Mandatory rules for rendering lists, tables, and paginated data. Enforces the DataDisplay component pattern, DataList, DataTable, RowActions, and pagination. Apply whenever displaying server-fetched data. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Data Display Rule

> The `<DataDisplay>` component owns the data-fetching loop. Pages compose presentation only.

---

> **Navigation:** [← orchestra](../orchestra.md)


## Component Map

```
src/modules/data-display/
├── DataDisplay.tsx                     ← Wrapper: fetch + actions + delete dialog
├── RowActions.tsx                      ← Edit/Delete kebab menu
├── index.ts                            ← Public exports
├── parts/
│   ├── DataTable.tsx                   ← Table view (TanStack Table)
│   └── DataList.tsx                    ← List/card view, optional scrollable
├── hooks/
│   ├── useDataDisplay.ts               ← Paginated fetch loop
│   └── useInfiniteScroll.ts            ← Infinite scroll fetch loop
└── store/useDataDisplayStore.ts        ← Shared state (data, pagination, loading, error)
```

---

## When to Use Which Part

| Scenario                           | Component / Mode                           |
| ---------------------------------- | ------------------------------------------ |
| Tabular data, fixed columns        | `<DataTable>`                              |
| Cards / list items, custom layout  | `<DataList>` (no `scrollable`)             |
| Long feed, infinite-load on scroll | `<DataList scrollable>` + `infiniteScroll` |
| Manual page-by-page control        | `<DataDisplay>` default (paginated)        |

---

## ✅ Do

| #   | Rule                                                                                                                                      | Reason                                                                       |
| --- | ----------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| 1   | Wrap the page content with `<DataDisplay endpoint params ...>`                                                                            | Centralizes fetch state, loading, error, pagination                          |
| 2   | Pass `endpoint` as `API_ENDPOINTS.{MODULE}.BASE` (string from `api-endpoints.ts`)                                                         | Consistent with service layer                                                |
| 3   | Stabilize the `params` object with `useState` or `useMemo`                                                                                | Prevents infinite refetch loops (effect deps watch `JSON.stringify(params)`) |
| 4   | For infinite scroll, set both `infiniteScroll` and `<DataList scrollable>`                                                                | Sentinel and scroll container must coexist                                   |
| 5   | Use `flex-1 min-h-0` on the scrollable `DataList` inside a `flex flex-col` parent with bounded height (`h-screen`, `fixed inset-0`, etc.) | Without `min-h-0`, flex children can grow and trigger page-level scrollbar   |
| 6   | Read rows via `useDataDisplayStore()` inside child components                                                                             | Keeps presentation decoupled from fetch logic                                |
| 7   | Pass `actions={{ edit: true, delete: true }}` and handle `onEdit` from the page                                                           | Delete dialog is built-in; edit is delegated                                 |

---

## ❌ Don't

| #   | Anti-pattern                                                             | Why                                                                                                                       |
| --- | ------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------- |
| 1   | Call `usersService.getAll()` directly inside a page useEffect            | `<DataDisplay>` already does this — duplication causes double fetch                                                       |
| 2   | Build pagination UI by hand inside the page                              | `<DataDisplay>` renders `<PaginationControl>` automatically                                                               |
| 3   | Inline the params object literally → `params={{ workspaceId: '...' }}`   | New object every render → infinite refetch                                                                                |
| 4   | Add `overflow: hidden` to `html`/`body` to fight scrollbars              | Breaks every other page that needs page-level scroll                                                                      |
| 5   | Use `IntersectionObserver` against the viewport for infinite scroll      | Causes double scrollbar when content overflows the page; the built-in `DataList` uses an in-container `onScroll` listener |
| 6   | Hardcode height like `h-[calc(100vh-6rem)]` on the scrollable `DataList` | Brittle; rely on `flex-1 min-h-0` inside a bounded flex parent                                                            |
| 7   | Mutate `useDataDisplayStore` from inside child views                     | Only the hooks (`useDataDisplay`, `useInfiniteScroll`) write to the store                                                 |
| 8   | Mix `infiniteScroll` and `pagination` in the same `<DataDisplay>`        | They are mutually exclusive modes                                                                                         |

---

## Page Layout for Scrollable List (mandatory pattern)

```tsx
<div className='fixed inset-0 flex justify-center overflow-hidden py-8'>
  <div className='flex flex-col w-full max-w-2xl h-full'>
    <DataDisplay
      endpoint={API_ENDPOINTS.PRODUCT.BASE}
      params={params}
      itemPerPage={50}
      infiniteScroll
      actions={{ edit: true, delete: true }}
      onEdit={(row) => openEdit(row)}
    >
      <ProductList />
    </DataDisplay>
  </div>
</div>
```

```tsx
function ProductList() {
  const { data } = useDataDisplayStore();
  const rows = data as IProduct[];
  return (
    <DataList scrollable className='flex-1 min-h-0'>
      <ul className='flex flex-col gap-2 px-5 pt-5'>
        {rows.map((row) => (
          <ProductCard key={row.id} row={row} />
        ))}
      </ul>
    </DataList>
  );
}
```

> `fixed inset-0` is the only reliable way to anchor the scroll container to the viewport without touching global CSS.

---

## Hard Constraints

| # | Constraint |
|---|-----------|
| 1 | One `<DataDisplay>` per page — store is a module singleton, not per-instance |
| 2 | `DataTable` and `DataList` must be direct `children` of `DataDisplay` |
| 3 | Always import from `@/modules/data-display` — never from internal paths |
| 4 | Do not use `DataDisplay` for local/mock data — requires a real API endpoint |

---

## Definition of Done

- [ ] `<DataDisplay>` is the single source of fetch — no parallel `useEffect(fetch)` in the page
- [ ] `params` is memoized (`useState` / `useMemo`) — never an inline object literal
- [ ] CRUD endpoint follows the `/add`, `/get-all`, `/get-one`, `/update`, `/delete` contract
- [ ] For infinite scroll: `infiniteScroll` flag + `<DataList scrollable>` + `flex-1 min-h-0`
- [ ] Page wrapper uses `fixed inset-0` (or another bounded container) when full-height scroll is needed
- [ ] Edit/Delete actions go through `actions` prop + `onEdit` callback — no custom row buttons
- [ ] No `IntersectionObserver` against viewport, no `overflow: hidden` on `body`/`html`
