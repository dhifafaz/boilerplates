| Name | Description |
|------|-------------|
| app-layout | Rules for building and maintaining the application layout shell. Covers AppLayout, AppHeader, shell components, route structure with Outlet, and the separation between layout-level and page-level code. Load whenever creating or modifying layout files, AppHeader, AppLayout, or route wrappers. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# App Layout Rules (React / TypeScript)

> Always load the companion skill (`skills/app-layout/SKILL.md`) alongside this rule.

---

> **Navigation:** [← orchestra](../orchestra.md)


## 1. File Locations

```
src/
├── components/layouts/
│   ├── AppLayout.tsx          ← shell: header + collapsible sidebar + <Outlet />
│   ├── AppHeader.tsx          ← topbar — brand, nav tabs, clock, status
│   └── AppSidebar.tsx         ← (when needed) sidebar content
└── config/menu/
    ├── app.menu.ts             ← main nav tabs (visible to all authenticated users)
    ├── administrator.menu.ts   ← admin panel menus (role-gated)
    └── index.ts                ← re-exports + ALL_MENUS()
```

**Rules:**

- Layout components live in `src/components/layouts/` — never in `src/pages/`, `src/components/ui/`, or `src/layouts/`
- One `AppLayout.tsx` per application — never duplicate
- Layout files do not import page-level components

---

## 2. Route Structure — Layout via Outlet

All authenticated routes MUST be nested under `AppLayout` using React Router `<Outlet />`.

### ✅ Correct

```tsx
// main.routes.tsx
{
  path: '/',
  element: <AuthGuard><AppLayout /></AuthGuard>,
  children: [
    { index: true, element: <Dashboard /> },
    { path: 'prediksi-risiko', element: <PrediksiRisiko /> },
  ],
}
```

### ❌ Wrong

```tsx
// ❌ Each route renders its own layout — no shared shell
{ path: '/', element: <AuthGuard><Dashboard /></AuthGuard> }
{ path: '/prediksi-risiko', element: <AuthGuard><PrediksiRisiko /></AuthGuard> }
```

---

## 3. AppLayout Structure

```tsx
export default function AppLayout() {
  return (
    <div className="flex flex-col min-h-screen bg-background">
      <AppHeader /> {/* ← always at top */}
      <div className="flex flex-1 overflow-hidden">
        <aside>{/* sidebar — optional */}</aside>
        <main className="flex-1 overflow-auto">
          <Outlet /> {/* ← page content goes here */}
        </main>
      </div>
    </div>
  );
}
```

**Rules:**

- `<Outlet />` is the ONLY place page content renders — never hardcode page content in AppLayout
- Sidebar state (open/closed) is managed inside AppLayout — not in a global store
- `AppHeader` receives `onToggleSidebar` callback only — it does not own sidebar state

---

## 4. AppHeader Rules

| Element              | Rule                                                                               |
| -------------------- | ---------------------------------------------------------------------------------- |
| Hamburger            | Calls `onToggleSidebar` prop — no direct state access                              |
| Brand (logo + title) | Hardcoded in AppHeader — not driven by config                                      |
| Nav tabs             | Driven by `APP_MENU` from `src/config/menu/app.menu.ts` — filter `show && enabled` |
| Clock                | Local `useClock()` hook — `setInterval` 1s, cleared on unmount                     |
| Online status        | Local `useOnlineStatus()` hook — `navigator.onLine` + event listeners              |
| Shell icons          | Phosphor Web CSS only — `<i className="ph ph-{name}">` — no React icon imports     |

**Forbidden in AppHeader:**

- ❌ Page-specific data fetching
- ❌ Direct route navigation (use `<NavLink>`, not `useNavigate`)
- ❌ Importing from `lucide-react` or any React icon package
- ❌ Hardcoded menu items — always read from `APP_MENU`

---

## 5. Menu Config Separation

| File                    | Contains                                 | Used By                           |
| ----------------------- | ---------------------------------------- | --------------------------------- |
| `app.menu.ts`           | `APP_MENU` — top-level nav tabs          | `AppHeader` nav loop              |
| `administrator.menu.ts` | `ADMINISTRATOR_MENU` — admin panel items | Admin sidebar                     |
| `index.ts`              | `ALL_MENUS()` — spreads both             | Permission checker, global search |

**Rules:**

- Never import `ADMINISTRATOR_MENU` in `AppHeader`
- Never import `APP_MENU` in admin sidebar components
- Always import from `@/config/menu/app.menu` (specific) or `@/config/menu` (via index)

---

## 6. Shell vs Page Components

| Characteristic                    | Layout (`components/layouts/`) | Page (`pages/{name}/`) |
| --------------------------------- | --------------------------- | ---------------------- |
| Renders once per session          | ✅                          | ❌                     |
| Can access global auth state      | ✅                          | ✅                     |
| Can fetch page-specific data      | ❌                          | ✅                     |
| Receives data props from pages    | ❌                          | —                      |
| Mounted/unmounted on route change | ❌                          | ✅                     |

---

## ✅ Pre-Submission Checklist

- [ ] All authenticated routes nested under `AppLayout` with `<Outlet />`
- [ ] `AppHeader` reads nav from `APP_MENU`, not hardcoded
- [ ] Shell icons use `<i className="ph ph-{name}">` — no lucide-react imports
- [ ] Sidebar state owned by `AppLayout`, not a global store
- [ ] No page content hardcoded inside `AppLayout`
- [ ] `app.menu.ts` and `administrator.menu.ts` are separate files with distinct exports
- [ ] `src/config/menu/index.ts` exports `ALL_MENUS()`
