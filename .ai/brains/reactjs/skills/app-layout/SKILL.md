| Name | Description |
|------|-------------|
| app-layout | Step-by-step guide to build the application layout shell from scratch. Covers AppLayout, AppHeader, shell components, route nesting with Outlet, and menu config separation. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# App Layout Skill (React / TypeScript)

---

## Step 1 — Create menu config files

### `src/config/menu/app.menu.ts`

Top-level nav tabs visible to all authenticated users.

```ts
import type { IMenu } from "@/types/menu";

export const APP_MENU: IMenu[] = [
  {
    id: "xxxxx", // unique 5-7 char — check SKILL.md menu-config for existing IDs
    idParent: "",
    display: "Dashboard",
    name: "dashboard",
    path: "/",
    show: true,
    search: true,
    enabled: true,
    group: "data",
    type: "menu",
    icon: "gauge", // Phosphor icon slug
    seo: { title: "Dashboard", description: "" },
    additional: {
      container: "full",
      iconType: "phosphor",
      iconStyle: "regular",
      iconStyleActive: "fill",
      mainPage: true,
      redirectToEnabled: false,
      redirectTo: "",
    },
    privileges: [
      { label: "View", value: "view", description: "", type: "administrator" },
    ],
  },
];
```

### `src/config/menu/administrator.menu.ts`

Admin panel menus — role-gated, rendered in admin sidebar only.

```ts
import type { IMenu } from "@/types/menu";

export const ADMINISTRATOR_MENU: IMenu[] = [
  // add admin menus here
];
```

### `src/config/menu/index.ts`

```ts
export { APP_MENU } from "./app.menu";
export { ADMINISTRATOR_MENU } from "./administrator.menu";

import { APP_MENU } from "./app.menu";
import { ADMINISTRATOR_MENU } from "./administrator.menu";

export const ALL_MENUS = () => [...APP_MENU, ...ADMINISTRATOR_MENU];
```

---

## Step 2 — Create AppHeader

The header content is dynamic — adjust according to project needs. Minimum required components:

```tsx
// src/components/layouts/AppHeader.tsx
import { NavLink } from "react-router-dom";
import { cn } from "@/utils/cn";
import { APP_MENU } from "@/config/menu/app.menu";

interface AppHeaderProps {
  onToggleSidebar?: () => void;
}

export function AppHeader({ onToggleSidebar }: AppHeaderProps) {
  const visibleNav = APP_MENU.filter((item) => item.show && item.enabled);

  return (
    <header className="flex items-center gap-4 px-4 h-12 bg-neutral-800 border-b border-neutral-700 shrink-0 select-none">
      <button
        onClick={onToggleSidebar}
        aria-label="Toggle sidebar"
        className="text-neutral-300 hover:text-neutral-50 p-1 rounded"
      >
        <i className="ph ph-list text-[18px]" aria-hidden="true" />
      </button>

      {/* Nav tabs — driven by APP_MENU */}
      <nav className="flex items-center gap-1">
        {visibleNav.map((item) => (
          <NavLink
            key={item.id}
            to={item.path}
            end={item.path === "/"}
            className={({ isActive }) =>
              cn(
                "flex items-center gap-1.5 px-3 py-1.5 rounded text-p12 font-semibold uppercase tracking-wider transition-colors",
                isActive
                  ? "bg-secondary-500 text-neutral-50"
                  : "text-neutral-400 hover:text-neutral-200 hover:bg-neutral-700",
              )
            }
          >
            {item.display}
          </NavLink>
        ))}
      </nav>

      <div className="flex-1" />

      {/* Right slot — add brand, clock, status, actions as needed */}
    </header>
  );
}
```

**Optional additions** — add according to project needs:

| Element        | Hook / util                                                   |
| -------------- | ------------------------------------------------------------- |
| Live clock     | `useClock()` — `setInterval` 1s, cleared on unmount           |
| Online status  | `useOnlineStatus()` — `navigator.onLine` + event listeners    |
| Brand / logo   | Hardcoded in AppHeader — not driven by config                 |
| Action buttons | Inline — gunakan Phosphor icon `<i className="ph ph-{name}">` |

---

## Step 3 — Create AppLayout

```tsx
// src/components/layouts/AppLayout.tsx
import { useState } from "react";
import { Outlet } from "react-router-dom";
import { AppHeader } from "@/components/layouts/AppHeader";
import { cn } from "@/utils/cn";

export default function AppLayout() {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  return (
    <div className="flex flex-col min-h-screen bg-background">
      <AppHeader onToggleSidebar={() => setSidebarOpen((v) => !v)} />
      <div className="flex flex-1 overflow-hidden">
        <aside
          className={cn(
            "bg-neutral-800 border-r border-neutral-700 overflow-y-auto transition-all duration-200 shrink-0",
            sidebarOpen ? "w-60" : "w-0",
          )}
        >
          {/* sidebar content */}
        </aside>
        <main className="flex-1 overflow-auto">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
```

---

## Step 4 — Wire routes with Outlet

```tsx
// src/routes/main.routes.tsx
import AppLayout from "@/components/layouts/AppLayout";
import AuthGuard from "./guards/AuthGuard";
import { lazy } from "react";

const Dashboard = lazy(() => import("@/pages/dashboard/index"));

const mainRoutes = [
  {
    path: "/",
    element: (
      <AuthGuard>
        <AppLayout />
      </AuthGuard>
    ),
    children: [
      { index: true, element: <Dashboard /> },
      // add more children here — they render inside <Outlet />
    ],
  },
];

export default mainRoutes;
```

---

## Adding a New Page

1. Create `src/pages/{page-name}/index.tsx`
2. Add entry to `APP_MENU` in `app.menu.ts` (follow `menu-config` rules for unique ID)
3. Add child route in `main.routes.tsx`
4. The page automatically appears in AppHeader nav and renders inside `<Outlet />`

---

## Adding an Admin Page

1. Create page at `src/pages/administrator/{page-name}/index.tsx`
2. Add entry to `ADMINISTRATOR_MENU` in `administrator.menu.ts`
3. Add child route under the admin route group in `admin.routes.tsx` with `<RoleGuard allowedRoles={['admin']}>`
