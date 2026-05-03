| Name | Description |
|------|-------------|
| sidebar | Step-by-step guide to build and fix the app sidebar using shadcn/ui. Covers CSS variables, active state, trigger placement, and common sidebar bugs. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Sidebar Skill (React / TypeScript)

> Step-by-step guide to build and fix the app sidebar using shadcn/ui.

---

> **Navigation:** [← orchestra](../orchestra.md)


## Step 1 — Verify CSS Variables

Before anything else, confirm `src/styles/variables.css` has:

```css
:root {
  --sidebar:                    var(--bg-secondary);
  --sidebar-foreground:         var(--text-color-primary);
  --sidebar-primary:            var(--primary-base);
  --sidebar-primary-foreground: var(--text-color-on-accent);
  --sidebar-accent:             var(--primary-light);
  --sidebar-accent-foreground:  var(--primary-bold);
  --sidebar-border:             var(--border-primary);
  --sidebar-ring:               var(--primary-soft);
}
.dark {
  /* same set with dark-mode token values */
}
```

And `src/styles/theme.css` `@theme inline` has all `--color-sidebar-*` aliases.

If missing → add them. Without these the sidebar renders transparent.

---

## Step 2 — Ensure `useIsMobile` Hook Exists

shadcn Sidebar requires `src/hooks/use-mobile.ts`:

```ts
import { useEffect, useState } from 'react';
const MOBILE_BREAKPOINT = 768;
export function useIsMobile() {
  const [isMobile, setIsMobile] = useState(false);
  useEffect(() => {
    const mql = window.matchMedia(`(max-width: ${MOBILE_BREAKPOINT - 1}px)`);
    const onChange = () => setIsMobile(mql.matches);
    mql.addEventListener('change', onChange);
    setIsMobile(mql.matches);
    return () => mql.removeEventListener('change', onChange);
  }, []);
  return isMobile;
}
```

---

## Step 3 — Build AppSidebar

```tsx
// src/components/layout/AppSidebar.tsx
import { ClipboardList, LayoutDashboard, Settings } from 'lucide-react';
import { useLocation, NavLink } from 'react-router-dom';
import {
  Sidebar, SidebarContent, SidebarFooter, SidebarGroup,
  SidebarGroupLabel, SidebarHeader, SidebarMenu, SidebarMenuButton,
  SidebarMenuItem, SidebarTrigger, useSidebar,
} from '@/components/ui/sidebar';

const NAV_ITEMS = [
  { href: '/',      label: 'Dashboard', icon: LayoutDashboard },
  { href: '/tasks', label: 'Task List', icon: ClipboardList },
];

function NavItem({ href, label, icon: Icon }) {
  const { pathname } = useLocation();
  const isActive = pathname === href || pathname.startsWith(href + '/');
  return (
    <SidebarMenuItem>
      <SidebarMenuButton asChild isActive={isActive} tooltip={label}>
        <NavLink to={href}>
          <Icon className="size-4" />
          <span>{label}</span>
        </NavLink>
      </SidebarMenuButton>
    </SidebarMenuItem>
  );
}

export function AppSidebar() {
  const { open } = useSidebar();
  return (
    <Sidebar collapsible="icon">
      <SidebarHeader>
        <div className="flex items-center justify-between px-3 py-2">
          <div className="flex items-center gap-2">
            <ClipboardList className="size-5 shrink-0 text-primary" />
            {open && <span className="font-semibold text-p14">Vibe FS</span>}
          </div>
          <SidebarTrigger className="size-7" />
        </div>
      </SidebarHeader>

      <SidebarContent>
        <SidebarGroup>
          <SidebarGroupLabel>Menu</SidebarGroupLabel>
          <SidebarMenu>
            {NAV_ITEMS.map((item) => <NavItem key={item.href} {...item} />)}
          </SidebarMenu>
        </SidebarGroup>
      </SidebarContent>

      <SidebarFooter>
        <SidebarMenu>
          <NavItem href="/config" label="Settings" icon={Settings} />
        </SidebarMenu>
      </SidebarFooter>
    </Sidebar>
  );
}
```

---

## Step 4 — Wrap Layout in SidebarProvider

```tsx
// src/components/layout/AppLayout.tsx
import { SidebarProvider, SidebarInset } from '@/components/ui/sidebar';
import { AppSidebar } from './AppSidebar';
import { AppHeader } from './AppHeader';

export function AppLayout({ children, title }) {
  return (
    <SidebarProvider>
      <AppSidebar />
      <SidebarInset>
        <AppHeader title={title} />
        <main className="flex-1 overflow-auto">{children}</main>
      </SidebarInset>
    </SidebarProvider>
  );
}
```

---

## Common Fixes

### Fix: Active nav item not highlighted
- Cause: `isActive` not passed to `SidebarMenuButton`
- Fix: compute `isActive` from `useLocation().pathname` and pass as prop

### Fix: Logo/text overlaps trigger button
- Cause: `SidebarTrigger` outside sidebar, or `group-data-[collapsible=icon]:hidden` not working
- Fix: move trigger INSIDE `<SidebarHeader>`, use `{open && <span>text</span>}` for conditional text

### Fix: Sidebar transparent / no background
- Cause: `--sidebar-*` CSS variables undefined
- Fix: add to `variables.css` and `theme.css`

### Fix: Invalid HTML warning (`<a>` inside `<button>`)
- Cause: `<NavLink>` wrapping `<SidebarMenuButton>` without `asChild`
- Fix: add `asChild` to `SidebarMenuButton` so it renders as the NavLink element
