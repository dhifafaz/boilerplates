| Name | Description |
|------|-------------|
| features | Mandatory rules for organizing business domain code in src/features/. Defines when to create a feature folder, what goes inside it, and how it relates to pages/, components/, and modules/. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Features Rule

> `src/features/` contains self-contained business domains. A feature owns its components, hooks, store, types, and services — and exposes them through a single barrel export.

---

> **Navigation:** [← orchestra](../orchestra.md)


## What is a Feature

A feature is a **business domain** that:
- Spans 2+ pages or involves significant shared logic
- Has its own state (Zustand slice) tied to domain data
- Has components and hooks that only make sense within that domain
- Is too large or too opinionated to live in `components/` or `modules/`

**Examples:** `auth`, `file-upload`, `workspace`, `billing`, `notification`

---

## Folder Structure

```
src/features/{name}/
├── components/         ← UI components specific to this domain
│   └── {Name}Card.tsx
├── hooks/              ← domain hooks (may call the service or read the store)
│   └── use{Name}.ts
├── store/              ← Zustand slice for this domain
│   └── use{Name}Store.ts
├── types/              ← domain-specific types and interfaces
│   └── {name}.types.ts
├── services/           ← optional — if the domain has complex service logic
│   └── {name}.service.ts
└── index.ts            ← barrel export — ONLY public API of this feature
```

Minimal feature (no service layer needed):

```
src/features/auth/
├── components/
│   └── LoginForm.tsx
├── hooks/
│   └── useAuth.ts
├── store/
│   └── useAuthStore.ts
├── types/
│   └── auth.types.ts
└── index.ts
```

---

## Barrel Export (`index.ts`)

Every feature MUST have an `index.ts` that explicitly lists its public API:

```ts
// src/features/auth/index.ts
export { LoginForm } from './components/LoginForm';
export { useAuth } from './hooks/useAuth';
export { useAuthStore } from './store/useAuthStore';
export type { TAuthUser, TLoginPayload } from './types/auth.types';
```

- Only export what other parts of the app are allowed to use
- Do NOT re-export internal implementation details

---

## Import Rules

```ts
// ✅ Always import from the barrel
import { LoginForm, useAuth } from '@/features/auth';

// ❌ Never import from internal paths
import { LoginForm } from '@/features/auth/components/LoginForm';
```

---

## ✅ Do

| # | Rule | Reason |
|---|------|--------|
| 1 | Create a feature folder when a domain spans 2+ pages or has shared state | Keeps domain logic co-located and prevents it from polluting global folders |
| 2 | Export only through `index.ts` | Enforces encapsulation — internals can be refactored without breaking callers |
| 3 | Keep the feature store scoped to domain data only | Cross-feature state goes in `src/stores/`, not inside a feature |
| 4 | Place domain-specific types in `features/{name}/types/` | Avoids polluting global `src/types/` with domain-specific shapes |
| 5 | Name the feature folder in `kebab-case` | Consistent with all other folder naming in the project |
| 6 | Keep `pages/{page}/` thin — delegate logic to the feature | Pages import from `features/`, they do not duplicate the logic |

---

## ❌ Don't

| # | Anti-pattern | Why |
|---|-------------|-----|
| 1 | Import directly from `@/features/auth/components/LoginForm` | Breaks encapsulation — internals must only be reached through `index.ts` |
| 2 | Cross-import between features → `features/billing` imports from `features/auth` | Creates tight coupling; share via `src/stores/` or `src/services/` instead |
| 3 | Put a feature component in `src/components/domain/` | `components/domain/` is for truly domain-agnostic reusable UI, not business-specific code |
| 4 | Create a feature for logic used by only one page | Use `src/pages/{page}/parts/` and `src/pages/{page}/hooks/` instead |
| 5 | Put fetch logic directly in a feature component | Use a hook inside `features/{name}/hooks/` — components stay presentational |
| 6 | Use a feature store as global app state | Feature store owns only its domain data; global state goes in `src/stores/` |
| 7 | Skip `index.ts` and let pages import internal paths | Makes the feature impossible to refactor safely |

---

## Feature vs Other Folders

| Code | Where | Condition |
|------|-------|-----------|
| Button, Input, Badge | `components/ui/` | Atomic, no domain knowledge |
| AppLayout, Sidebar | `components/layouts/` | App shell structure |
| EChartWrapper, MapboxWrapper | `components/wrappers/` | 3rd-party lib adapter |
| DataDisplay, DataTable | `modules/data-display/` | Reusable system with fetch + store, domain-agnostic |
| LoginForm, useAuth | `features/auth/` | Domain-specific, spans multiple pages |
| StatsPanel (dashboard only) | `pages/dashboard/parts/` | Used by exactly one page |
| useUserList (used 2+ pages) | `src/hooks/` | Global hook, no domain ownership |
| JWT token, session state | `src/stores/` | Cross-feature global state |

---

## Definition of Done

- [ ] Feature folder is `kebab-case` under `src/features/`
- [ ] `index.ts` barrel exists and lists all public exports
- [ ] No other feature imports from this feature's internal paths
- [ ] No cross-feature imports — shared state goes through `src/stores/`
- [ ] Feature store owns only domain data, not global app state
- [ ] Pages using this feature import only from `@/features/{name}`
- [ ] Types used only inside the feature are in `features/{name}/types/`, not `src/types/`
