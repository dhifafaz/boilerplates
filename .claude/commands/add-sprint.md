# Command: /add-sprint

Add a new sprint to an existing project. Scaffolds the sprint folder, `sprint.md`, and task files.
Constraints: [`.claude/rules/plan/sprint-planning.md`](../rules/plan/sprint-planning.md)

Usage: `/add-sprint <path-to-brief>`

> **Pre-condition:** `plan/00-blueprint.md` and `plan/01-sprint-planning.md` must already exist.
> If either is missing, stop and tell the user to run `/setup-plan` first.

---

## STEP 1 — READ INPUTS

Load all three in parallel:

1. The brief file passed as argument (e.g. `plan/brief/feat-checkout.md`)
   - Supports `.md`, `.txt`, `.jpg`, `.png`, `.pdf` — use vision for images
2. `plan/01-sprint-planning.md` — to determine the next sprint number
3. `plan/00-blueprint.md` — to validate scope alignment

> If any file is missing, stop and tell the user what is needed before proceeding.

---

## STEP 2 — DETERMINE SPRINT NUMBER & DETECT PLATFORMS

### 2A — Sprint Number
- Count existing rows in `plan/01-sprint-planning.md`
- Next sprint number = last sprint number + 1 (zero-padded, e.g. `03`)
- Derive sprint folder name from brief: `{NN}-{kebab-case-feature-name}`

### 2B — Detect Active Platforms
Scan `apps/` subfolders to determine which platforms are initialized:

| Folder present | Platform active |
| -------------- | --------------- |
| `apps/be/`     | `backend`       |
| `apps/web/`    | `web`           |
| `apps/mobile/` | `mobile`        |

Store as `ACTIVE_PLATFORMS`. Only scaffold subfolders for active platforms.

---

## STEP 3 — CONFIRM WITH USER

Present a summary and wait for CONFIRM:

```
─────────────────────────────────────────
  ADD SPRINT — PREVIEW
─────────────────────────────────────────

Sprint   : Sprint {NN} - {Sprint Name}
Goal     : {1-sentence goal from brief}
Platforms: {list from ACTIVE_PLATFORMS}
Folder   : plan/backlog/{NN}-{name}/

Tasks to scaffold:
  backend/ → {task list, or "task-001-blank.md" if no tasks planned}
  web/     → {task list, or "task-001-blank.md" if no tasks planned}
  mobile/  → {task list, or "task-001-blank.md" if no tasks planned}

─────────────────────────────────────────
  Type CONFIRM to proceed, or correct above.
─────────────────────────────────────────
```

**HARD STOP** — do not write any files until user replies CONFIRM.

---

## STEP 4 — EXECUTE

After CONFIRM, run in this order:

### 4A — Append to `plan/01-sprint-planning.md`

Add a new row to the sprint table (append only — never modify existing rows):

```markdown
| Sprint {NN} - {Name} | {short goal} | 📋 Planned | {depends on, or -} | [{brief filename}](./{brief path}) | [/backlog/{NN}-{name}/](./backlog/{NN}-{name}/) | {today's date} | - | - |
```

### 4B — Scaffold Sprint Folder

All sprints go to `plan/backlog/{NN}-{name}/` — never to `plan/active/` during scaffolding.

```
plan/backlog/{NN}-{name}/
├── sprint.md
├── backend/
│   └── task-001-{name}.md
├── web/
│   └── task-001-{name}.md
└── mobile/
    └── task-001-{name}.md
```

**Rules:**
- Only create platform subfolders for `ACTIVE_PLATFORMS`
- Platform with no planned tasks → create `task-001-blank.md` (with "tasks TBD" note)
- Task file numbering: 3-digit zero-padded — `task-001`, `task-002`, `task-003`
- Task filename: `task-{nnn}-{kebab-name}.md` — e.g. `task-001-user-auth.md`
- All task checkboxes start as `- [ ]` — never pre-complete

#### `sprint.md` Template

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
- [ ] Status in `sprint-planning.md` is updated to ✅ Done

---

> **Ref:** [Sprint Planning](../../01-sprint-planning.md) | [Blueprint](../../00-blueprint.md)
```

> Only include platform sections that are in `ACTIVE_PLATFORMS`.

#### `task-{nnn}-{name}.md` Template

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

#### `task-001-blank.md` Template (Placeholder)

```markdown
# Task 001 — (Blank — Tasks TBD)

> **Sprint:** {NN}-{sprint_name} | **Platform:** {platform} | **Status:** ⏳ Pending

---

## Overview

Tasks for this platform have not yet been planned. Update this file when the sprint starts.

## TODOs

- [ ] (tasks TBD)
```

---

## STEP 5 — OUTPUT SUMMARY

```
─────────────────────────────────────────
  SPRINT ADDED
─────────────────────────────────────────

[SPRINT PLAN]  plan/01-sprint-planning.md  ← row appended
[SCAFFOLDED]   plan/backlog/{NN}-{name}/
                 ├── sprint.md
                 ├── backend/task-001-{name}.md
                 └── web/task-001-{name}.md

ACTIVE PLATFORMS : {ACTIVE_PLATFORMS}

NEXT STEP: Move plan/backlog/{NN}-{name}/ → plan/active/ when ready to start
─────────────────────────────────────────
```
