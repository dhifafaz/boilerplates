# Project Guide

> Read this file **first**. Master index for workflow, skills, rules, and conventions.

---

## 1. Project Overview

> Full context (business, users, architecture, API): [plan/00-blueprint.md](plan/00-blueprint.md)

**Stage:** `MVP` — POC ✅ · MVP 🔄 · Production ⏳

**Stacks:** `apps/web` · `apps/mobile` · `apps/be-svc`

---

## 2. Context Loading (On Demand)

Classify task first — load only what's needed:

| Task size | Example | Load |
|-----------|---------|------|
| Micro (typo, rename, 1-line) | fix variable name | nothing — just do it |
| Small (single file) | update one component | relevant skill only |
| Medium (feature, multi-file) | new screen + API call | agents → rules → skills for that stack |
| Large (cross-platform) | new feature web + mobile + backend | full orchestra load, parallelize agents |

**Orchestra files** (load only when task size requires):

| Scope | File |
|-------|------|
| Agent routing | [.claude/agents/orchestra.md](.claude/agents/orchestra.md) |
| Rules | [.claude/rules/orchestra.md](.claude/rules/orchestra.md) |
| Skills | [.claude/skills/orchestra.md](.claude/skills/orchestra.md) |
| Design system | [design/design-system.md](design/design-system.md) — UI tasks only |

> Start from orchestra — never load individual skill/rule files directly.

---

## 3. Mandatory Workflow

```
[1] Stack Selection → read skills + rules orchestra for chosen stack
        ↓
[2] Design System → ask user: default / choose / custom
        ↓
[3] Planning → /setup-plan  (blueprint → sprint-planning → sprint files)
        ↓
[4] Implementation → follow active sprint in plan/active/{sprint}/
```

Sprint files are grouped by status:

| Folder | Meaning |
|--------|---------|
| `plan/backlog/{sprint}/` | Planned, not started |
| `plan/active/{sprint}/` | Currently in progress |
| `plan/archive/{sprint}/` | Completed or abandoned |

Move sprint folder manually: `backlog/ → active/` to start · `active/ → archive/` when done.

- New project (no boilerplate) → read [.claude/skills/builder.md](.claude/skills/builder.md) first
- Design system decision → saved to [.claude/rules/design-system.md](.claude/rules/design-system.md)
- Planning details → [.claude/rules/sprint-planning.md](.claude/rules/sprint-planning.md)

---

## 4. Docs (load on demand)

| Need | File |
|------|------|
| API endpoints & response shape | [docs/api-spec.md](docs/api-spec.md) |
| DB schema & relations | [docs/database-schema.md](docs/database-schema.md) |
| Fixtures & mock data | [docs/mock-data.md](docs/mock-data.md) |

---

## 5. Decision Tree

| Situation | Action |
|-----------|--------|
| New feature request | Check [plan/active/](plan/active/) for current sprint → task found: execute · not found: check [plan/backlog/](plan/backlog/) → move sprint to active → execute |
| API / endpoint question | Read [docs/api-spec.md](docs/api-spec.md) first |
| Data structure / table | Read [docs/database-schema.md](docs/database-schema.md) |
| Test / dev data needed | Read [docs/mock-data.md](docs/mock-data.md) — use existing fixtures only |
| Create a new file | Read `rules/{stack}/orchestra.md` → determine path & name |
| UI work | Load design tokens first: [design/design-system.md](design/design-system.md) · not locked: go to Step 2 |
| Add / change stack | Read `skills/{stack}/orchestra.md` + `rules/{stack}/orchestra.md` → update blueprint |
| Create / improve a skill | Read [.claude/skills/skill-creator/SKILL.md](.claude/skills/skill-creator/SKILL.md) |
| Start without planning | Blueprint is mandatory — offer condensed version (30 min) |

---

## 6. Git & Conventions

**Branches:** `master` (prod) · `staging` (pre-prod) · `epic-development` (feature integration)

**Language:** Documents → English · Code & comments → English

---

_Last updated: see git log_
