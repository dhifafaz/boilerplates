| Name | Description |
|------|-------------|
| sidebar | Rules for building and maintaining AppSidebar. Covers shadcn sidebar setup, CSS variables, active state, trigger placement, and common bugs. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Sidebar Rule (React / TypeScript)

> Covers: shadcn sidebar setup, CSS variables, active state, trigger placement, and common bugs.

---

> **Navigation:** [← orchestra](../orchestra.md)


## 1. CSS Variables (REQUIRED before any sidebar renders)

All sidebar CSS variables **must** exist in `variables.css` under both `:root` and `.dark` before using shadcn Sidebar components. Missing variables cause transparent/invisible sidebar.

```css
/* variables.css — add to both :root and .dark blocks */
--sidebar:                    <surface token>;
--sidebar-foreground:         <text token>;
--sidebar-primary:            <primary color token>;
--sidebar-primary-foreground: <text on primary token>;
--sidebar-accent:             <accent surface token>;
--sidebar-accent-foreground:  <accent text token>;
--sidebar-border:             <border token>;
--sidebar-ring:               <focus ring token>;
```

And in `theme.css` `@theme inline`:

```css
--color-sidebar:                    var(--sidebar);
--color-sidebar-foreground:         var(--sidebar-foreground);
--color-sidebar-primary:            var(--sidebar-primary);
--color-sidebar-primary-foreground: var(--sidebar-primary-foreground);
--color-sidebar-accent:             var(--sidebar-accent);
--color-sidebar-accent-foreground:  var(--sidebar-accent-foreground);
--color-sidebar-border:             var(--sidebar-border);
--color-sidebar-ring:               var(--sidebar-ring);
```

---

## 2. Active Navigation State

### ✅ Correct pattern

```tsx
import { useLocation, NavLink } from 'react-router-dom';
import { SidebarMenuButton } from '@/components/ui/sidebar';

function NavItem({ href, label, icon: Icon }) {
  const { pathname } = useLocation();
  const isActive = pathname === href || pathname.startsWith(href + '/');

  return (
    <SidebarMenuItem>
      <SidebarMenuButton asChild isActive={isActive}>
        <NavLink to={href}>
          <Icon />
          <span>{label}</span>
        </NavLink>
      </SidebarMenuButton>
    </SidebarMenuItem>
  );
}
```

**Key points:**
- Use `useLocation()` to compute `isActive` — do NOT rely on NavLink's render prop `isActive` when inside `SidebarMenuButton`
- Pass `isActive` to `SidebarMenuButton` as a prop — this applies the correct active styles
- Use `asChild` to render `SidebarMenuButton` as the NavLink element

### ❌ Wrong patterns

```tsx
// ❌ NavLink wraps SidebarMenuButton — invalid HTML (a > button)
<NavLink to={href}>
  <SidebarMenuButton>...</SidebarMenuButton>
</NavLink>

// ❌ CSS group selector for active — unreliable with shadcn sidebar
className="group-data-[active=true]:font-bold"
```

---

## 3. Sidebar Trigger Placement

**SidebarTrigger must live INSIDE the sidebar header**, not outside in AppHeader.

```tsx
// ✅ Correct — trigger inside sidebar
<Sidebar>
  <SidebarHeader>
    <div className="flex items-center justify-between px-3 py-2">
      <div className="flex items-center gap-2">
        <Logo />
        {open && <span>App Name</span>}
      </div>
      <SidebarTrigger />
    </div>
  </SidebarHeader>
</Sidebar>

// ❌ Wrong — trigger in AppHeader causes logo/trigger overlap
<header>
  <SidebarTrigger />
  <span>Page Title</span>
</header>
```

---

## 4. Collapsed State — Text Visibility

Use `useSidebar().open` (React state) to conditionally render text — **not** CSS group selectors.

```tsx
// ✅ Correct
const { open } = useSidebar();
{open && <span className="font-semibold">App Name</span>}

// ❌ Wrong — CSS selector unreliable when sidebar state changes
<span className="group-data-[collapsible=icon]:hidden">App Name</span>
```

---

## 5. Provider Requirement

Wrap the entire layout in `SidebarProvider`. `useSidebar()` throws if called outside.

```tsx
export function AppLayout({ children, title }) {
  return (
    <SidebarProvider>
      <AppSidebar />
      <SidebarInset>
        <AppHeader title={title} />
        <main>{children}</main>
      </SidebarInset>
    </SidebarProvider>
  );
}
```

---

## 6. Config Menu Placement

Settings/config menu item belongs in `<SidebarFooter>`, separated from main nav:

```tsx
<SidebarFooter>
  <SidebarMenu>
    <NavItem href="/config" label="Settings" icon={Settings} />
  </SidebarMenu>
</SidebarFooter>
```

---

## ✅ Pre-Submission Checklist

- [ ] All `--sidebar-*` variables defined in `variables.css` `:root` AND `.dark`
- [ ] All `--color-sidebar-*` aliases in `theme.css` `@theme inline`
- [ ] Active nav item highlighted — uses `useLocation()` + `isActive` prop on `SidebarMenuButton`
- [ ] No invalid HTML (`<a>` wrapping `<button>`) — use `asChild` pattern
- [ ] `SidebarTrigger` is inside `<SidebarHeader>`, not in AppHeader
- [ ] Collapsed text hidden via `useSidebar().open` React state (not CSS group selectors)
- [ ] `SidebarProvider` wraps the entire layout
- [ ] `src/hooks/use-mobile.ts` exists and exports `useIsMobile`
- [ ] Config/settings menu is in `<SidebarFooter>`
