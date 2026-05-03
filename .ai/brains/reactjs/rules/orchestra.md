```json
{
  "name": "reactjs-rules-orchestra",
  "description": "Entry point for all React/TypeScript frontend rules. AI reads this first to decide which rule file to load."
}
```

# React / TypeScript — Rules Orchestra

> Read this file first. Load only the specific rule file(s) relevant to your current task.
> Never load all files blindly.

## Directory Index

| File                                                 | Scope                                                                                                     | Load When                                                                                                         |
| ---------------------------------------------------- | --------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| [api-design/RULE.md](api-design/RULE.md)             | `API_ENDPOINTS` constants, service files, payload types, response types                                   | **Making any API call, writing a service, or defining endpoint paths** — primary reference: `fusion-openapi.json` |
| [architecture/RULE.md](architecture/RULE.md)         | Overall architectural decisions, folder layout, file naming, TypeScript strict typing, layering conventions | Reviewing or deciding on architectural patterns, creating new files, organizing folders                           |
| [slicing-ui/RULE.md](slicing-ui/RULE.md)             | Component slicing, page/parts structure, UI composition                                                   | Building or refactoring UI components and pages                                                                   |
| [state-management/RULE.md](state-management/RULE.md) | Zustand stores, global state                                                                              | Creating or modifying state stores                                                                                |
| [form/RULE.md](form/RULE.md)                         | Form handling, validation with Yup/React Hook Form                                                        | Implementing forms and input validation                                                                           |
| [error-handling/RULE.md](error-handling/RULE.md)     | Error boundaries, try-catch patterns, error states                                                        | Implementing error handling in components or services                                                             |
| [data-display/RULE.md](data-display/RULE.md)         | DataDisplay component, DataList, DataTable, RowActions, pagination                                        | Rendering lists, tables, or any data fetched from the API                                                         |
| [service/RULE.md](service/RULE.md)                   | Service file structure, `createResourceService` factory, CRUD pattern                                     | Writing or reviewing service files                                                                                |
| [menu-config/RULE.md](menu-config/RULE.md)           | Menu IDs, `idParent`, paths, privileges, `tactical` shape                                                 | Adding, removing, or modifying any menu item                                                                      |
| [design-system/RULE.md](design-system/RULE.md)       | Font loading, color tokens, CSS variables, typography scale — source of truth: `./design/tokens-web.json` | **Any UI work** — always load alongside `slicing-ui/RULE.md`                                                      |
| [auth-guard/RULE.md](auth-guard/RULE.md)             | AuthGuard / RoleGuard usage, bypassing guard for apps without login                                       | Setting up routes, adding/removing auth protection                                                                |
| [responsive/RULE.md](responsive/RULE.md)             | Mobile-first layout, breakpoints, responsive patterns                                                     | Building any new page or component — mandatory for every feature                                                  |
| [sidebar/RULE.md](sidebar/RULE.md)                   | Sidebar CSS variables, active state, trigger placement, common bugs                                       | Building or modifying AppSidebar, navigation menu                                                                 |
| [app-layout/RULE.md](app-layout/RULE.md)             | AppLayout shell, AppHeader, route nesting via Outlet, menu config separation                              | Creating or modifying layout files, AppHeader, AppLayout, route wrappers                                          |
| [icon/RULE.md](icon/RULE.md)                         | Phosphor Web CSS icon usage, `renderIcon()`, weight variants, forbidden libraries                         | Adding icons to any component                                                                                     |
| [features/RULE.md](features/RULE.md)                 | Feature folder structure, barrel exports, when to use `features/` vs `pages/` vs `modules/`               | Creating a new business domain that spans 2+ pages or has shared state/components                                 |
| [modules/RULE.md](modules/RULE.md)                   | Conventions for building reusable systems in `src/modules/` (store + fetch + UI)                          | Creating a new module or using/extending anything in `src/modules/`                                               |
| [visualization/RULE.md](visualization/RULE.md)       | Charts, graphs, data visualization components (ECharts / Recharts)                                        | Building any chart or data visualization UI                                                                       |
| [switch-theme/RULE.md](switch-theme/RULE.md)     | Design system switching rules — never manually edit generated `variables.css`, semantic-only token usage, font matching, dark mode compliance | Switching design system (tactical/fusion), re-applying design tokens, or fixing theme variables |

## Reading Order

1. This file — establishes what is available and when to load it.
2. **Always load `design-system/RULE.md`** for any UI work.
3. **Always load `responsive/RULE.md`** for any new page or component.
4. **Always load `api-design/RULE.md`** when writing service files or calling the API.
5. Load additional rule files as needed per task (see table above).

## Trigger Conditions

| Task                                         | Files to Load                                            |
| -------------------------------------------- | -------------------------------------------------------- |
| Making API calls or writing a service        | `api-design`, `service`                                  |
| Adding a new API endpoint constant           | `api-design`                                             |
| Creating a new page or component             | `architecture`, `slicing-ui`, `design-system`, `responsive` |
| Managing global state                        | `state-management`, `api-design`                            |
| Building a form                              | `form`, `slicing-ui`                                        |
| Error handling                               | `error-handling`                                            |
| Reviewing folder/naming conventions          | `architecture`                                              |
| Showing data list / table                    | `data-display`                                              |
| Adding a new page / configuring routes       | `architecture`, `auth-guard`                                |
| Using or building anything in `src/modules/` | `modules`, `state-management`                               |
| Adding or modifying menu items               | `menu-config`                                              |
| Setting up routes / auth                     | `auth-guard`                                               |
| Building or fixing sidebar                   | `sidebar`, `design-system`                                  |
| Design token / font / color issues           | `design-system`                                             |
| Responsive / mobile layout issues            | `responsive`                                                |
| Building or modifying AppLayout / AppHeader  | `app-layout`, `icon`                                        |
| Adding any icon to a component               | `icon`                                                      |
| Building a new business domain feature       | `features`, `architecture`, `state-management`              |
| Building charts or data visualization        | `visualization`                                             |
| Switching or re-applying design system theme | `switch-theme`, `design-system`                             |

## Quick Forbidden Patterns (All Modules)

- ❌ Hardcoded URL strings in service files — use `API_ENDPOINTS.*` from `api-endpoints.ts`
- ❌ Direct `axios` import or `fetch` — use `apiClient` from `api-client.ts`
- ❌ `apiClient.get(...)` for `get-all` endpoints — must be `apiClient.post(...)` with body
- ❌ `delete('/feature/delete/' + id)` path segment — use `params: { id }` query param
- ❌ Inline interfaces inside services or components — put in `src/types/*.types.ts`
- ❌ Page-specific components in `src/components/` — use `src/pages/{page}/parts/`
- ❌ Page file without `Page` suffix → `index.tsx`, `Dashboard.tsx` — must be `DashboardPage.tsx`
- ❌ `.then().catch()` chains — use `async/await`
- ❌ `any` type — use explicit types or `unknown`
- ❌ Path names not matching `fusion-openapi.json`
- ❌ Hardcoded hex colors — use design token classes
- ❌ Missing font in `index.html` matching active design system (Inter for Fusion, Montserrat for Tactical) — check `switch-theme/RULE.md`
- ❌ `<AuthGuard>` on routes when app has no login — check `auth-guard/RULE.md`
- ❌ No responsive classes — every page must support mobile/tablet/desktop
- ❌ Import from `lucide-react`, `@phosphor-icons/react`, or `react-icons` — use Phosphor Web CSS
- ❌ Page content hardcoded in `AppLayout` — use `<Outlet />` only
- ❌ `APP_MENU` imported in admin sidebar or `ADMINISTRATOR_MENU` imported in AppHeader
- ❌ Cross-imports between `features/` — shared state goes through `src/stores/`
- ❌ Feature component imported from internal path — always use `@/features/{name}` barrel
- ❌ Feature created for logic used by only one page — use `pages/{page}/parts/` instead

## When to Update This File

Add a row to the Directory Index table above whenever a new `*/RULE.md` file is added to this folder.
