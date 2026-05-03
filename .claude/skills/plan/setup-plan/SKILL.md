---
name: setup-plan
description: Phase 2 execution detail for the /setup-plan command. Load this file only when the user has confirmed the polished brief and Phase 2 is triggered. Handles blueprint creation, sprint-planning changelog, and sprint folder scaffolding.
---

# Skill: setup-plan — Phase 2 Execution

Invoked after user confirms the polished brief in Phase 1 (see [`commands/setup-plan.md`](../../commands/setup-plan.md)).
Constraints: [`rules/sprint-planning.md`](../../rules/sprint-planning.md) · [`rules/plan/architecture-reference.md`](../../rules/plan/architecture-reference.md)

---

## Step Order (MANDATORY — do not skip or reorder)

```
2A → Confirm ACTIVE_PLATFORMS (from Phase 1 — no re-scan)
2B → Write plan/00-blueprint.md  (append revision if file exists)
2C → Write plan/changelog/sprint-planning.md  (append revision if file exists)
2D → Scaffold sprint folders  ← auto, do not wait for user
2E → Verify & output summary
```

---

## 2A — Confirm ACTIVE_PLATFORMS

Use the `ACTIVE_PLATFORMS` value already detected in Phase 1A of the command.
**Do NOT re-scan `apps/`** — use the cached result to avoid drift.

```
ACTIVE_PLATFORMS = [web, backend]     ← example, use Phase 1 result
```

> If `ACTIVE_PLATFORMS` is empty, proceed — sprint folders will be scaffolded without platform subfolders.
> Platform subfolders will be added when `python .ai init` is run later.

✅ Confirm platforms before moving to 2B.

---

## 2B — Create or Revise `plan/00-blueprint.md`

> HIGH-LEVEL, NON-TECHNICAL. Readable by product owners, clients, founders.
> See [`rules/plan/architecture-reference.md`](../../rules/plan/architecture-reference.md) for what is allowed.

**Before writing:**
- If the file **does not exist** → create it using the template below.
- If the file **already exists and is non-empty** → **append** a `## Revision [Date]` section with updated content. Do NOT modify or delete existing content.

Required sections:

- Project name and 1-2 sentence summary (plain language)
- Feature list (plain language, no technical terms)

Template:

```markdown
# 📘 Blueprint — {Project Name}

> **Version:** 1.0.0 | **Created At:** {date} | **Status:** Planning

---

## 1. Project Description

{1-2 sentence description of what the project is, who it is for, and the main problem it solves}

---

## 2. Core Features

### {Feature Name}
{High-level explanation of what this feature does}

### {Feature Name}
{High-level explanation of what this feature does}

---

*This document is the primary guide for the {Project Name} project.*
*Update it (by adding a revision section at the bottom) whenever there are significant changes to the goals or core features.*
```

✅ Write the file before moving to 2C.

---

## 2C — Create or Revise `plan/changelog/sprint-planning.md`

> Source of truth for all sprints. Update whenever a sprint is created or its status changes.
> **ABSOLUTE RULE:** After writing a new sprint row here, immediately run 2D to scaffold it — do NOT wait.

**Before writing:**
- If the file **does not exist** → create it using the template below.
- If the file **already exists** → **append** new sprint rows to the existing table. Do NOT overwrite or delete existing sprint rows.

Template:

```markdown
# Sprint Planning

| Sprint | Goal | Status | Depends On | Brief | References | Created At | Started At | Completed At |
|--------|------|--------|------------|-------|------------|------------|------------|--------------|
| Sprint 01 - {Name} | {short goal} | 📋 Planned | - | [brief/{name}.jpg](../brief/{name}.jpg) | [/backlog/01-{name}/](../backlog/01-{name}/) | {date} | - | - |
| Sprint 02 - {Name} | {short goal} | 📋 Planned | Sprint 01 | - | [/backlog/02-{name}/](../backlog/02-{name}/) | {date} | - | - |

---

*This file is updated whenever a sprint status changes, a new sprint is added, or when a phase begins/ends.*
```

✅ Write the file before moving to 2D.

---

## 2D — Scaffold Sprint Folders (AUTO — no user prompt needed)

For every sprint in the confirmed brief, scaffold immediately.

**All sprints go to `plan/backlog/`** — nothing goes to `plan/active/` during setup.
The user manually moves a sprint folder to `plan/active/` when ready to start.

### Folder Structure

```
plan/backlog/{NN}-{sprint-name}/
├── sprint.md
├── backend/
│   └── task-001-{task_name}.md
├── web/
│   └── task-001-{task_name}.md
└── mobile/
    └── task-001-{task_name}.md
```

Rules:
- Folder name: `{NN}-{kebab-case}` — e.g. `01-auth`, `02-file-upload`
- Only create platform subfolders for `ACTIVE_PLATFORMS`
- Platform in `ACTIVE_PLATFORMS` with no planned tasks → create `task-001-blank.md`
- Task file numbering: 3-digit zero-padded — `task-001`, `task-002`
- Task filename: `task-001-kebab-name.md`
- All TODOs start as `- [ ]` — never pre-complete

### `sprint.md` Template

```markdown
---
name: "SPRINT {NN} - {Sprint Name}"
description: "{1–3 sentences describing what this sprint delivers end-to-end}"
---

# 🏃 SPRINT {NN} - {Sprint Name}

> **Created At:** {date} | **Status:** ⏳ Backlog

---

## Goals

{1–3 sentences describing what this sprint delivers end-to-end}

## Scope & Progress

### 🌐 Web Tasks
| Task | Description | Status | Assignee |
|---|---|---|---|
| [task-001-{name}](./web/task-001-{name}.md) | {short description} | ⏳ Pending | - |

### ⚙️ Backend Tasks
| Task | Description | Status | Assignee |
|---|---|---|---|
| [task-001-{name}](./backend/task-001-{name}.md) | {short description} | ⏳ Pending | - |

### 📱 Mobile Tasks
| Task | Description | Status | Assignee |
|---|---|---|---|
| [task-001-{name}](./mobile/task-001-{name}.md) | {short description} | ⏳ Pending | - |

## Definition of Done

- [ ] All tasks across all platforms are completed (all TODOs checked)
- [ ] API is integrated with the frontend
- [ ] No blocker bugs
- [ ] Status in `sprint-planning.md` (changelog) is updated to ✅ Done

---

> **Ref:** [Sprint Planning](../../changelog/sprint-planning.md) | [Blueprint](../../00-blueprint.md)
```

### `task-{nnn}-{name}.md` Template

```markdown
# Task {NNN} — {Task Name}

> **Sprint:** {NN}-{sprint_name} | **Platform:** {backend | web | mobile} | **Status:** ⏳ Pending

---

## Overview

{1–2 sentences describing what this task implements and why}

## TODOs

- [ ] {Specific implementation step}
- [ ] {Specific implementation step}
- [ ] {Specific implementation step}

## Notes

{Optional: constraints, references to rules files, external docs, or design decisions}
```

### `task-001-blank.md` Template (Placeholder)

```markdown
# Task 001 — (Blank — Tasks TBD)

> **Sprint:** {NN}-{sprint_name} | **Platform:** {platform} | **Status:** ⏳ Pending

---

## Overview

Tasks for this platform have not yet been planned. Update this file when the sprint starts.

## TODOs

- [ ] (tasks TBD)
```

✅ Scaffold all sprint folders before moving to 2E.

---

## 2E — Verify & Output

Verify all files were created, then output:

```
─────────────────────────────────────────
  PLAN SETUP COMPLETE
─────────────────────────────────────────

[BLUEPRINT]     plan/00-blueprint.md
[SPRINT PLAN]   plan/changelog/sprint-planning.md

[SPRINTS SCAFFOLDED — all in backlog]
  plan/backlog/{NN}-{sprint-name}/
    ├── sprint.md
    ├── backend/task-001-{name}.md  ← only if backend in ACTIVE_PLATFORMS
    └── web/task-001-{name}.md     ← only if web in ACTIVE_PLATFORMS

ACTIVE PLATFORMS : {ACTIVE_PLATFORMS or "none — add on python .ai init"}
BACKLOG SPRINTS  : {list — all sprints, in priority order}

NEXT STEP:
  {if no apps/ yet}  → python .ai init --template={stack} to scaffold a platform
  {if apps/ exists}  → Move plan/backlog/01-{first}/ to plan/active/ when ready to start
─────────────────────────────────────────
```
