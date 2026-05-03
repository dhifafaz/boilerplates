---
name: reactjs-skills-orchestra
description: "Entry point for all React/TypeScript frontend skills. AI reads this first to decide which skill file to load."
---

# React / TypeScript — Skills Orchestra

> Read this file first. Load only the specific skill file(s) relevant to your current task.
> Never load all files blindly.

## Directory Index

| File                        | Scope                                                                             | Load When                                                                      |
| --------------------------- | --------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ |
| [architecture/SKILL.md](architecture/SKILL.md)     | Overall app architecture decisions, folder layout, file placement, naming conventions, patterns | Reviewing or deciding on architectural patterns, creating, moving, or renaming any file |
| [slicing-ui/SKILL.md](slicing-ui/SKILL.md)       | Component slicing, Atomic Design, Fusion Design System token chain                | Building or refactoring UI components and pages                                |
| [state-management/SKILL.md](state-management/SKILL.md) | Zustand stores, global state patterns                                             | Creating or modifying state stores                                             |
| [form/SKILL.md](form/SKILL.md)             | Form handling, React Hook Form + Yup validation                                   | Implementing forms and input validation                                        |
| [error-handling/SKILL.md](error-handling/SKILL.md)   | Error boundaries, try-catch patterns, error states                                | Implementing error handling in components or services                          |
| [service/SKILL.md](service/SKILL.md)          | Service files, `createResourceService` factory, CRUD pattern                      | Writing service files, calling the API                                         |
| [data-display/SKILL.md](data-display/SKILL.md)     | DataDisplay, DataList, DataTable, infinite scroll, pagination                     | Rendering lists, tables, or paginated data                                     |
| [menu-config/SKILL.md](menu-config/SKILL.md)      | `ADMINISTRATOR_MENU`, `MANAGER_MENU`, all menu IDs and paths                      | Adding, removing, or modifying menu items; checking existing IDs or `idParent` |
| [design-system/SKILL.md](design-system/SKILL.md)    | Font, color tokens, CSS variables, dark mode — source: `./design/tokens-web.json` | Fixing font/color issues, adding new CSS variables, design token compliance    |
| [auth-guard/SKILL.md](auth-guard/SKILL.md)       | Enable/disable AuthGuard, route protection patterns                               | Setting up or removing auth guards from routes                                 |
| [responsive/SKILL.md](responsive/SKILL.md)       | Mobile-first layout, breakpoints, responsive patterns                             | Building any new page/component, fixing mobile layout issues                   |
| [sidebar/SKILL.md](sidebar/SKILL.md)          | Build AppSidebar, active state, trigger, CSS vars, common fixes                   | Building or fixing sidebar/navigation                                          |
| [app-layout/SKILL.md](app-layout/SKILL.md)       | Build AppLayout, AppHeader, menu config files, route wiring with Outlet           | Creating layout shell or adding new pages/routes                               |
| [icon/SKILL.md](icon/SKILL.md)             | Phosphor Web CSS usage, `renderIcon()`, weight reference, menu config wiring      | Adding or changing icons in any component                                      |
| [features/SKILL.md](features/SKILL.md)         | Scaffold a feature folder: types → store → hook → component → barrel export       | Creating a new feature under `src/features/` from scratch                      |
| [modules/SKILL.md](modules/SKILL.md)           | Scaffold a reusable module: types → store → hook → component → barrel export      | Creating or extending a self-contained system in `src/modules/` (used by 2+ features) |
| [visualization/SKILL.md](visualization/SKILL.md)    | Charts, graphs, data visualization components (ECharts / Recharts)                | Building any chart or data visualization UI                                    |
| [switch-theme/SKILL.md](switch-theme/SKILL.md)  | Switch between Tactical and Fusion design systems, regenerate `variables.css`, update font and dark mode | Switching design systems, re-applying design tokens, or fixing theme after a token update |

## Reading Order

1. This file — establishes what is available and when to load it.
2. Load the specific skill file(s) matching your current task (see table above).
3. Never load all skill files at once.

## Trigger Conditions

| Task                                          | Files to Load                                            |
| --------------------------------------------- | -------------------------------------------------------- |
| Creating any new file or component            | `architecture`                                              |
| Building UI from a Figma design               | `slicing-ui`, `architecture`, `design-system`               |
| Creating a new page or component              | `architecture`, `slicing-ui`, `design-system`, `responsive` |
| Managing global state                         | `state-management`                                          |
| Building a form                               | `form`, `slicing-ui`                                        |
| Error handling                                | `error-handling`                                            |
| Calling the API / CRUD service                | `service`, `data-display`                                   |
| Table with pagination                         | `data-display`                                              |
| Infinite scroll list                          | `data-display`                                              |
| New feature folder from scratch               | `features`, `architecture`, `state-management`              |
| New reusable module (used by 2+ features)     | `modules`, `state-management`                               |
| Adding or modifying a menu item               | `menu-config` ← always start here                           |
| Checking if a menu ID exists                  | `menu-config`                                               |
| Wiring a new route to a menu                  | `menu-config`, `architecture`                               |
| Font not loading / wrong design               | `design-system`                                             |
| Adding/removing auth guard                    | `auth-guard`                                                |
| Responsive / mobile layout                    | `responsive`                                                |
| Sidebar transparent / overlap / active state  | `sidebar`, `design-system`                                  |
| Building layout shell / AppHeader / AppLayout | `app-layout`                                                |
| Adding a new page or route                    | `app-layout`, `architecture`                                |
| Adding icons to any component                 | `icon`                                                      |
| Building a new business domain feature        | `features`, `architecture`, `state-management`              |
| Switching or updating design system theme     | `switch-theme`, `design-system`                             |

## When to Update This File

Add a row to the Directory Index table above whenever a new `*/SKILL.md` file is added to this folder.
