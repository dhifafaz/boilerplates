| Name | Description |
|------|-------------|
| auth-guard | How to enable, disable, or configure AuthGuard and RoleGuard in routes. Covers enabling auth, removing guard for apps without login, and role-based access control setup. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Auth Guard Skill (React / TypeScript)

> How to enable, disable, or configure AuthGuard in routes.

---

> **Navigation:** [← orchestra](../orchestra.md)


## Scenario A — Remove Guard (App Has No Login Yet)

1. Open `src/routes/main.routes.tsx`
2. Remove all `<AuthGuard>` and `<RoleGuard>` wrappers
3. Keep the route element clean — just `<AppLayout>` + page component

```tsx
// Before
{ path: '/tasks', element: <AuthGuard><AppLayout title="Task List"><TaskListPage /></AppLayout></AuthGuard> }

// After
{ path: '/tasks', element: <AppLayout title="Task List"><TaskListPage /></AppLayout> }
```

4. Check `src/routes/auth.routes.tsx` — no change needed, auth routes can stay for future use
5. No changes to `AuthGuard.tsx` itself — just stop using it in routes

---

## Scenario B — Enable Guard (Auth is Implemented)

1. Verify `src/routes/guards/AuthGuard.tsx` reads token from `useAuthStore`
2. Verify `/auth/login` route exists in `src/routes/auth.routes.tsx`
3. Wrap ALL protected routes in `main.routes.tsx` with `<AuthGuard>`

```tsx
const mainRoutes: RouteObject[] = [
  {
    path: '/',
    element: (
      <AuthGuard>
        <AppLayout title="Dashboard"><Dashboard /></AppLayout>
      </AuthGuard>
    ),
  },
  // ... all other protected routes
];
```

4. Public routes (already in `auth.routes.tsx`) need NO guard

---

## Scenario C — Role-Based Guard

Nest `<RoleGuard>` inside `<AuthGuard>`:

```tsx
{
  path: '/admin',
  element: (
    <AuthGuard>
      <RoleGuard allowedRoles={['admin']}>
        <AppLayout title="Admin"><AdminPage /></AppLayout>
      </RoleGuard>
    </AuthGuard>
  ),
}
```

---

## Guard File Reference

```tsx
// src/routes/guards/AuthGuard.tsx
import { useAuthStore } from '@/stores/useAuthStore';
import { Navigate } from 'react-router-dom';

export function AuthGuard({ children }: { children: React.ReactNode }) {
  const token = useAuthStore((s) => s.token);
  if (!token) return <Navigate to="/auth/login" replace />;
  return <>{children}</>;
}
```
