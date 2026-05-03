# Command: /setup-plan

Set up all project plan documents. Runs a **3-phase intake → refine → execute flow**.
Execution detail lives in [`.claude/skills/plan/setup-plan/SKILL.md`](../skills/plan/setup-plan/SKILL.md).
Full rules: [`.claude/rules/plan/sprint-planning.md`](../rules/plan/sprint-planning.md).

> ⚠️ `/setup-plan` only produces `plan/00-blueprint.md` and `plan/01-sprint-planning.md`.
> Sprint folder scaffolding is done separately via `/add-sprint <path-to-brief>`.

---

## PHASE 0 — INTAKE (USER INPUT REQUIRED)

> ⚠️ DO NOT skip this phase or assume intent from prior conversation.

### 0A — Check for Existing Plan Files

Before doing anything else:

1. Check if `plan/00-blueprint.md` already exists and is non-empty.
   - If **yes** → print a warning and ask the user:
     ```
     ⚠️  plan/00-blueprint.md already exists.
     Running /setup-plan will APPEND a revision — it will NOT overwrite existing content.
     Type CONTINUE to proceed, or CANCEL to abort.
     ```
     **HARD STOP** — wait for user response before continuing.
   - If **no** → continue to 0B.

### 0B — Check `plan/brief/` for an Existing Brief File

Before showing the manual form, scan `plan/brief/`:

- If the folder contains **any file** (`.md`, `.txt`, `.jpg`, `.png`, `.pdf`, etc.) that is not `.gitkeep`:
  - **Read or analyze the file directly** (use vision for images)
  - Extract: project intent, target users, core features, backend preference, and constraints
  - Skip the manual form — go directly to **Phase 1**
  - Print: `"📄 Brief found in plan/brief/ — reading it now…"`

- If the folder is **empty or only contains `.gitkeep`**:
  - Show the manual intake form below and wait for the user's response

### 0C — Manual Intake Form (only if plan/brief/ is empty)

Present this form to the user and WAIT for their response before proceeding:

```
─────────────────────────────────────────
  PROJECT BRIEF INTAKE
─────────────────────────────────────────

Before I setup the plan, please answer these points
(short answers are fine — I will polish them):

1. What are you building?
   → (example: "fashion marketplace", "inventory SaaS", "booking app")

2. Who are the target users?
   → (example: "seller + buyer", "internal admin", "B2C end users")

3. What are the core features? (rough list)
   → (example: "login, product catalog, cart, checkout, order tracking")

4. Backend preference?
   → [ ] Rust/Axum   [ ] Python/FastAPI   [ ] Undecided

5. Any specific constraints or requirements?
   → (example: specific payment gateway, multi-language, offline mode, etc.)

─────────────────────────────────────────
```

> Tech stack is NOT asked here — it is auto-detected from `apps/` in Phase 1.

**HARD STOP** — do not continue to Phase 1 until the user has answered (or a brief file was found).

---

## PHASE 1 — REFINE (AI POLISHES)

After receiving the user's raw input (or reading the brief file), synthesize it into a structured brief:

### 1A — Detect Initialized Stacks

Scan `apps/` subfolders to determine which platforms are initialized:

| Folder present | Platform active |
| -------------- | --------------- |
| `apps/be/`     | `backend`       |
| `apps/web/`    | `web`           |
| `apps/mobile/` | `mobile`        |

> If `apps/` is empty or does not exist, note "no platforms scaffolded yet — sprint tasks will be created when `/add-sprint` is run after platforms are initialized."
> **Only plan tasks for ACTIVE_PLATFORMS.**

Store the result as `ACTIVE_PLATFORMS` — this is passed to Phase 2 without re-scanning.

### 1B — Analyze & Fill Gaps

- Infer missing fields from context (e.g., "marketplace" → auth is required, categories needed)
- Assign features into sprints using sprint flexibility rules:
  - A sprint can contain one or more features
  - A feature can span multiple sprints
  - Sprint naming: `{NN}-{kebab-case}` — e.g. `01-auth`, `02-file-upload`
- Map sprint tasks only to `ACTIVE_PLATFORMS` detected in 1A
- Identify data models (MongoDB collections + Redis keys) — only if backend is active

### 1C — Output Polished Brief

Present the polished brief to the user in this format:

```
─────────────────────────────────────────
  POLISHED PROJECT BRIEF
─────────────────────────────────────────

PROJECT
  Name    : {project name}
  Type    : {e.g., marketplace, SaaS, booking platform}
  Users   : {target users}
  Summary : {1–2 sentence description}

DETECTED PLATFORMS
  {list of active platforms from apps/ scan, or "none yet — tasks will be added on /add-sprint"}

SPRINT PLAN — BACKLOG (all sprints, in priority order)
  1. SPRINT 01 - {Sprint Name} — {short description} [{platforms}]
  2. SPRINT 02 - {Sprint Name} — {short description} [{platforms}]
  3. SPRINT 03 - {Sprint Name} — {short description}
  ...

OPEN QUESTIONS (if any)
  - {anything the user should confirm before proceeding}

─────────────────────────────────────────
  Does this brief look correct?
  Type CONFIRM to proceed, or provide corrections.
─────────────────────────────────────────
```

**HARD STOP** — do not proceed to Phase 2 until user replies CONFIRM or provides corrections.
If corrections are given, revise the polished brief and present again.

---

## PHASE 2 — EXECUTE

Triggered **only after user replies CONFIRM** to the polished brief in Phase 1.

> **Constraint:** Never overwrite existing plan files.
> If `plan/00-blueprint.md` or `plan/01-sprint-planning.md` already exist → append a `## Revision [Date]` section. Do NOT delete or modify existing content.

Follow the execution steps in [`.claude/skills/plan/setup-plan/SKILL.md`](../skills/plan/setup-plan/SKILL.md).

The skill will execute in order: **2A → 2B → 2C → 2D**

- **2A** — Re-confirm `ACTIVE_PLATFORMS` (use result from Phase 1A — no re-scan needed)
- **2B** — Write `plan/00-blueprint.md` (or append revision if file exists)
- **2C** — Write `plan/01-sprint-planning.md` (or append revision if file exists)
- **2D** — Verify all files and print summary

> ⛔ **STOP HERE.** Do NOT scaffold sprint folders during `/setup-plan`.
> Sprint folders are created via `/add-sprint <path-to-brief>` for each sprint individually.
> Remind the user at the end: **"Run `/add-sprint` for each sprint listed in sprint-planning to scaffold its folder."**
