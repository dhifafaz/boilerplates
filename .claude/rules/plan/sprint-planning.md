# Rules: Sprint Planning System

Applied to **`/setup-plan`** and **`/add-sprint`**. Never generate plan files without a confirmed brief from the user.

> **Scope boundary:**
> - `/setup-plan` → only produces `plan/00-blueprint.md` and `plan/01-sprint-planning.md`
> - `/add-sprint` → scaffolds sprint folder, `sprint.md`, and task files for a single sprint

---

## PHASE 0 ΓÇö INTAKE (USER INPUT REQUIRED)

> ΓÜá∩╕Å DO NOT skip this phase or assume intent from prior conversation.

Present this form to the user and WAIT for their response before proceeding:

```
ΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇ
  PROJECT BRIEF INTAKE
ΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇ

Before I setup the plan, please answer these points
(short answers are fine ΓÇö I will polish them):

1. What are you building?
   ΓåÆ (example: "fashion marketplace", "inventory SaaS", "booking app")

2. Who are the target users?
   ΓåÆ (example: "seller + buyer", "internal admin", "B2C end users")

3. What are the core features? (rough list)
   ΓåÆ (example: "login, product catalog, cart, checkout, order tracking")

4. Backend preference?
   ΓåÆ [ ] Rust/Axum   [ ] Python/FastAPI   [ ] Undecided

5. Any specific constraints or requirements?
   ΓåÆ (example: specific payment gateway, multi-language, offline mode, etc.)

ΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇ
```

> Tech stack is NOT asked here ΓÇö it is auto-detected from `apps/` in Phase 2.

**HARD STOP** ΓÇö do not continue to Phase 1 until the user has answered.

---

## PHASE 1 ΓÇö REFINE (AI POLISHES)

After receiving the user's raw input, synthesize it into a structured brief:

### 1A ΓÇö Detect Initialized Stacks

Scan `apps/` subfolders to determine which platforms are initialized:

| Folder present | Platform active |
| -------------- | --------------- |
| `apps/be/`     | `backend`       |
| `apps/web/`    | `web`           |
| `apps/mobile/` | `mobile`        |

> If `apps/` is empty or does not exist, note "no platforms scaffolded yet" and continue.
> **Only generate plan tasks for platforms that exist.** Do not add web/mobile/backend tasks for stacks that haven't been initialized.

### 1B ΓÇö Analyze & Fill Gaps

- Infer missing fields from context (e.g., if "marketplace" ΓåÆ auth is required, categories needed)
- Assign features into sprints: **Sprint 1** (first deliverable) vs **Backlog** (rest)
- A sprint can contain more than one feature, or a feature can span multiple sprints
- Map sprints only to the detected platforms
- Identify data models (MongoDB collections + Redis keys) ΓÇö only if backend is active

### 1C ΓÇö Output Polished Brief

Present the polished brief to the user in this format:

```
ΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇ
  POLISHED PROJECT BRIEF
ΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇ

PROJECT
  Name    : {project name}
  Type    : {e.g., marketplace, SaaS, booking platform}
  Users   : {target users}
  Summary : {1ΓÇô2 sentence description}

DETECTED PLATFORMS
  {list of active platforms from apps/ scan, or "none yet"}

SPRINT PLAN ΓÇö BACKLOG (all sprints, in priority order)
  1. SPRINT 01 - {Sprint Name} ΓÇö {short description} [{platforms}]
  2. SPRINT 02 - {Sprint Name} ΓÇö {short description} [{platforms}]
  3. SPRINT 03 - {Sprint Name} ΓÇö {short description}
  ...

OPEN QUESTIONS (if any)
  - {anything the user should confirm before proceeding}

ΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇ
  Does this brief look correct?
  Type CONFIRM to proceed, or provide corrections.
ΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇ
```

**HARD STOP** ΓÇö do not proceed to Phase 2 until user replies CONFIRM or provides corrections.
If corrections are given, revise the polished brief and present again.

---

## PHASE 2 ΓÇö EXECUTE (PLAN GENERATION)

Triggered only after user confirms the brief.

> ΓÜá∩╕Å CRITICAL: Execute steps **IN THIS EXACT ORDER**: 2A ΓåÆ 2B ΓåÆ 2C ΓåÆ 2D.
> Do NOT skip or reorder steps. Do NOT proceed to 2D until 2B and 2C are fully written to disk.
> Γò« Do NOT scaffold sprint folders here ΓÇö that is done by `/add-sprint`.

### 2A ΓÇö Re-confirm Initialized Stacks

Before writing any file, re-scan `apps/` and record which platform folders exist.
Store the result as `ACTIVE_PLATFORMS` ΓÇö used in 2B, 2C to scope all generated content.

```
ACTIVE_PLATFORMS = [web, backend]     ΓåÉ example: only these two exist
```

Γ£à Confirm platforms before moving to 2B.

### 2B ΓÇö Create `plan/00-blueprint.md`

> ΓÜá∩╕Å This file is a HIGH-LEVEL, NON-TECHNICAL OVERVIEW. It must be readable by non-technical stakeholders (product owners, clients, founders).

Contents:

- Project name and 1ΓÇô2 sentence summary (plain language)
- Problem statement ΓÇö what pain point does this solve?
- Solution ΓÇö what does the product do?
- Target users ΓÇö who will use it?
- Actor & Role mapping ΓÇö who are the system actors and what they do (business-level, not class diagrams)
- Feature list ΓÇö plain language descriptions, no technical terms
- User flow ΓÇö described in plain steps (no code blocks)
- Key data entities ΓÇö conceptual objects the system manages (no schema, no data types)
- Non-goals ΓÇö what is explicitly excluded from MVP
- Success metrics ΓÇö measurable outcomes
- Risks & mitigations
- Development plan ΓÇö step-by-step, SA-level: capabilities activated per phase, actors served, business processes enabled, data managed

Template:

```markdown
# ≡ƒôÿ Blueprint ΓÇö {Project Name}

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

Γ£à Write the file before moving to 2C.

### 2C ΓÇö Create `plan/01-sprint-planning.md`

> ΓÜá∩╕Å This sprint planning document is the source of truth for all sprints.
> It lists all sprints, their statuses, dependencies, and reference documents.
> Update this file whenever a new sprint is created (via `/add-sprint`) or a sprint status changes.

Template structure:

```markdown
# Sprint Planning

| Sprint | Goal | Status | Depends On | Brief | References | Created At | Started At | Completed At |
|--------|------|--------|------------|-------|------------|------------|------------|--------------|
| Sprint 01 - {Name} | {short goal description} | ≡ƒôï Planned | - | [feat-xxx.md](./brief/feat-xxx.md) | [/backlog/01-{name}/](./backlog/01-{name}/) | {date} | - | - |
| Sprint 02 - {Name} | {short goal description} | ≡ƒôï Planned | Sprint 01 | [feat-yyy.md](./brief/feat-yyy.md) | [/backlog/02-{name}/](./backlog/02-{name}/) | {date} | - | - |

---

*This file is updated whenever a sprint status changes, a new sprint is added, or when a phase begins/ends.*
*To scaffold a sprint folder, run: `/add-sprint plan/brief/{brief-file}.md`*
```

Γ£à Write the file before moving to 2D.

### 2D ΓÇö Verify & Output

Verify both plan files were created/updated, then output:

```
ΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇ
  PLAN SETUP COMPLETE
ΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇ

[BLUEPRINT]     plan/00-blueprint.md          ΓåÉ high-level overview
[SPRINT PLAN]   plan/01-sprint-planning.md    ΓåÉ master list of sprints

ACTIVE PLATFORMS : {ACTIVE_PLATFORMS or "none ΓÇö add platforms via python .ai init"}
PLANNED SPRINTS  : {list ΓÇö all sprints, in priority order}

NEXT STEP:
  Sprint folders are NOT yet created.
  Run /add-sprint for each sprint to scaffold its folder and task files:

  ΓåÆ /add-sprint plan/brief/{sprint-01-brief}.md
  ΓåÆ /add-sprint plan/brief/{sprint-02-brief}.md
  ...
ΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇΓöÇ
```

---

## Rules

### General

- Never execute Phase 2 without explicit user confirmation from Phase 1
- Never generate plan files based on assumptions alone ΓÇö always confirm first
- Blueprint (`00-blueprint.md`) ΓÇö NON-TECHNICAL. Title, description, and high-level features.
- Sprint Planning (`01-sprint-planning.md`) ΓÇö Master tracking table for all sprints. Update this file regularly.
- Sprint folders (`plan/{backlog|active}/{NN}-{sprint-name}/`) ΓÇö TECHNICAL. Detailed implementation TODOs per platform.
- **Default: ALL sprints go to `plan/backlog/`** ΓÇö including the first one. Nothing goes to `plan/active/` during setup
- The user manually moves a sprint folder from `plan/backlog/` to `plan/active/` when ready to start it
- Platform task subfolders ONLY created for `ACTIVE_PLATFORMS`
- If `plan/` already has files, check what exists before overwriting
- **REVISION RULE (Append Only)**: Whenever there are changes to the blueprint, sprint-planning, or sprint.md, **DO NOT MODIFY/DELETE** existing content. Changes must be **APPENDED** (add a new revision section at the bottom, e.g., `## Revision [Date]`).
- All task checkboxes start as `- [ ]` ΓÇö never pre-complete
- AI updates TODOs to `- [x]` as each step is implemented ΓÇö do not batch-mark at the end
- After Phase 2 completes, update `apps/agent-memory.json` session state

---

### Sprint Flexibility

A sprint is NOT required to map 1:1 with a roadmap phase or a single feature. Valid configurations:

| Scenario | Example |
|---|---|
| One sprint = one feature | `01-auth` covers only the auth feature |
| One sprint = multiple features | `01-mvp-core` covers auth + product listing + checkout |
| One feature spans multiple sprints | `01-checkout-1` (cart flow) + `02-checkout-2` (payment) |
| Multiple phases in one sprint | `01-phase1-2` covers Fase 1 and Fase 2 deliverables |

When creating `sprint.md`, always describe which sprint-planning goals and features are covered in the **Goals** section.

---

### Architecture Reference Rule

When writing architecture references in ANY plan document (blueprint, roadmap, sprint.md, task files):

**ALLOWED ΓÇö High-level only:**
- `FastAPI (Python)`, `Rust (Axum)`, `Flutter (Dart)`, `React (TypeScript)`
- `MongoDB`, `Redis`
- General feature names: "user authentication", "file upload", "pagination"

**NOT ALLOWED in plan documents:**
- Library names: `Pydantic`, `Motor`, `Zustand`, `react-hook-form`, `Provider`
- ORM specifics: `BaseMongoRepository`, `Services.mongo()`
- State management tools: `useStore`, `useState`, `useQuery`
- Code-level implementation details

> These details belong in task files' TODOs, not in sprint.md or sprint-planning.

---

### Cross-Reference Rules (MANDATORY)

Three documents form a dependency chain: **Blueprint ΓåÆ Sprint Planning ΓåÆ Sprint**

#### 3a. Sprint progress ΓåÆ update Sprint Planning

After any sprint task is completed (TODO checked off):
- Update the specific task status in `sprint.md` task progress table.
- If ALL tasks in a sprint are complete, update the sprint status in `plan/01-sprint-planning.md` to Γ£à Done and set the Completed At date.

#### 3b. Sprint/Sprint Planning revision ΓåÆ update Blueprint (if scope changes)

If a revision to `sprint.md` or `plan/01-sprint-planning.md` causes a change to:
- Project goals or non-goals
- Target user segments
- Major feature additions or removals

Then `plan/00-blueprint.md` MUST also be updated (using Append-Only rule) to stay in sync.

#### 3c. Blueprint change ΓåÆ update Sprint Planning and Sprint

If `plan/00-blueprint.md` is updated:
- Review `plan/01-sprint-planning.md` ΓÇö update sprints or backlog to reflect the blueprint change
- Review active sprint `sprint.md` files ΓÇö update goals and scope if affected

#### Reference Links

Every `sprint.md` MUST have a footer reference line:
```markdown
> **Ref:** [Sprint Planning](../../01-sprint-planning.md) | [Blueprint](../../00-blueprint.md)
```
