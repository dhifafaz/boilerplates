| Name | Description |
|------|-------------|
| auth-guard | Rules for applying AuthGuard and RoleGuard on routes. Covers when to apply, when to bypass for apps without login, and role-based access control patterns. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Auth Guard Rule (React / TypeScript)

> Covers: when to apply AuthGuard/RoleGuard, when to bypass for apps without login.

---

> **Navigation:** [← orchestra](../orchestra.md)


## 1. When to Use Auth Guard

| Condition | Action |
|-----------|--------|
| App **has** a login/auth feature | Wrap protected routes with `<AuthGuard>` |
| App **does NOT** have login yet (in progress or deferred) | Remove `<AuthGuard>` from all routes until auth is implemented |
| Route is public (landing, login, register, OAuth callback) | Never wrap with `<AuthGuard>` |
| Role-based access needed | Use `<RoleGuard allowedRoles={[...]} />` inside `<AuthGuard>` |

---

## 2. Removing Guard for Apps Without Login

When the application does not yet implement authentication, **all** `<AuthGuard>` and `<RoleGuard>` wrappers must be removed from route definitions.

### ✅ Correct — no auth (development / feature-only mode)

```tsx
// src/routes/main.routes.tsx
const mainRoutes: RouteObject[] = [
  {
    path: '/',
    element: <AppLayout title="Dashboard"><Dashboard /></AppLayout>,
  },
  {
    path: '/tasks',
    element: <AppLayout title="Task List"><TaskListPage /></AppLayout>,
  },
];
```

### ❌ Wrong — guard present but no auth implementation

```tsx
// ❌ AuthGuard redirects to /auth/login which doesn't exist yet
{
  path: '/tasks',
  element: (
    <AuthGuard>
      <AppLayout title="Task List"><TaskListPage /></AppLayout>
    </AuthGuard>
  ),
}
```

---

## 3. Re-enabling Guards

When auth is ready to implement:

1. Verify `src/routes/guards/AuthGuard.tsx` reads token from `useAuthStore`
2. Verify `/auth/login` route exists in `src/routes/auth.routes.tsx`
3. Wrap ALL protected routes in `main.routes.tsx` with `<AuthGuard>`
4. Add `/auth/login` and `/auth/register` routes BEFORE re-enabling guards

---

## 4. Guard File Locations

```
src/routes/guards/
├── AuthGuard.tsx    ← checks JWT token, redirects to /auth/login if missing
└── RoleGuard.tsx    ← checks user roles, redirects to /forbidden if unauthorized
```

---

## ✅ Pre-Submission Checklist

- [ ] If app has no login → zero `<AuthGuard>` in routes
- [ ] If app has login → every non-public route is wrapped with `<AuthGuard>`
- [ ] `/auth/login` route exists before any `<AuthGuard>` is active
- [ ] `<RoleGuard>` is always nested inside `<AuthGuard>`, never standalone
