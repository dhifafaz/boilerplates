# Command: /init-project

Initialize a new generated project from scratch. Follows the mandatory INIT SEQUENCE (3A → 3B → 3C → 3D) before writing any application code.

---

## Pre-Execution (Always First)

1. Load `agent-memory.json` → resume state
2. Load `apps/orchestra.md` → know which files and features already exist
3. Read `agent-request.json` — this is the SSOT for all init decisions

---

## Step 1: Receive & Update Request

- Receive the generation request
- Update `agent-request.json` (merge — do not overwrite existing fields)

---

## Step 2: Determine Mode

| Condition | Mode |
|-----------|------|
| Project folder does NOT yet exist | **CREATE** → proceed through all steps below |
| Project folder already exists | **UPDATE** → skip to Step 4, incremental changes only |

---

## Step 3: INIT SEQUENCE (CREATE MODE ONLY)

⚠️ **THIS ORDER IS MANDATORY. DO NOT SHUFFLE OR SKIP ANY STEP.**

Each sub-step is a **HARD STOP** — do not proceed until the current sub-step is 100% complete.

---

### 3A — RESOLVE TEMPLATE

1. Read the `templates` field from `agent-request.json`
2. For each platform (frontend / backend / mobile):
   - Check whether the template folder exists at `.ai/template/{category}/{name}/`
   - If **NOT FOUND**: generate the template → save it to `.ai/template/{category}/{name}/` → STOP until ready
   - If **FOUND**: continue
3. Copy the template into the project folder:
   - `.ai/template/frontend/{name}/` → `./apps/web/`
   - `.ai/template/backend/{name}/` → `./apps/be/`
   - `.ai/template/mobile/{name}/` → `./apps/mobile/`

**Validation:**
- [ ] All required templates exist under `.ai/template/`
- [ ] All templates have been copied into the project folder
- [ ] No `Dockerfile` inside any copied template → if found, delete it before continuing

> **HARD STOP:** If any template is missing or copy is incomplete, DO NOT proceed to 3B.

---

### 3B — GENERATE DOCKER (PROJECT-LEVEL)

> Docker is a project concern, not a template concern. Generate fresh based on this project's stack.

1. Read `templates.frontend`, `templates.backend`, `database.type` from `agent-request.json`
2. Generate Docker files per `docker.md` rules:
   - `docker-compose.yml` → **always at the project root**
   - `.dockerignore` → **always at the project root**
   - `/frontend/Dockerfile` → if frontend exists
   - `/frontend/nginx.conf` → if frontend = React/Vite
   - `/backend/Dockerfile` → if backend exists
   - Patch `next.config.ts` with `output: 'standalone'` → if frontend = Next.js
3. `docker-compose.yml` MUST include a service for EVERY part of the stack

**Validation:**
- [ ] `docker-compose.yml` exists at the project root
- [ ] `.dockerignore` exists at the project root
- [ ] Every service has the correct context (`./frontend`, `./backend`)
- [ ] No hardcoded secrets — all use `env_file` or `${VAR}`
- [ ] No `Dockerfile` placed outside its service folder

> **HARD STOP:** If Docker is not complete, DO NOT proceed to 3C.

---

### 3C — INIT PLAN FOLDER

⚠️ **ALL FOLDERS AND PLAN FILES ARE MANDATORY. NO EXCEPTIONS.**

```
./plan/
  roadmap.md              ← overall feature status table
  active/
    {nn}-{feature}.md     ← REQUIRED: at least one plan file from day one
  backlog/
    {nn}-{feature}.md     ← one file per remaining feature
  bugs/                   ← starts empty
  archive/                ← starts empty
```

Steps:
1. Create `plan/roadmap.md` — table listing every feature with status `[ ]`
2. Create `plan/bugs/` and `plan/archive/` — empty, just create the folders
3. Create `plan/backlog/{nn}-{feature}.md` for every feature **except the first**
4. Create `plan/active/{nn}-{feature}.md` for the **first** feature

**Plan file format (mandatory):**

```markdown
# Feature {nn} — {Feature Name}

## Scope
- Short bullet describing what this feature covers

## Backend Tasks
- [ ] task description

## Frontend Tasks
- [ ] task description

## Notes
- Any relevant constraints or decisions
- **IMPORTANT**: You MUST refer to `.claude/skills` and `.claude/rules` to ensure alignment with the initialized template's standard.
```

**Validation:**
- [ ] `plan/roadmap.md` exists and lists all features
- [ ] `plan/active/` contains exactly one plan file
- [ ] `plan/backlog/` exists (may be empty only if one feature total)
- [ ] `plan/bugs/` exists
- [ ] `plan/archive/` exists
- [ ] Every feature except the first has a file in `plan/backlog/`

> **HARD STOP:** If any folder is missing or `plan/active/` is empty, DO NOT write application code.

---

### 3D — CREATE META FILES

Create these files before writing any application code:

- `agent-request.json` → already updated in Step 1
- `agent-memory.json` → initial session state
- `apps/orchestra.md` → empty index structure, appended to as files are created

---

### INIT COMPLETE

All checkpoints 3A → 3B → 3C → 3D must be green before a single line of application code is written.

---

## Step 4: Apply Changes

Load only the relevant domain files (selective loading):

| Task | Files to load |
|------|--------------|
| Backend | `rules/backend.md` + `rules/database.md` |
| Frontend | `rules/web.md` + `agents/frontend-engineer.md` |
| Mobile | `rules/mobile.md` + `agents/mobile-engineer.md` |

---

## Step 5: Plan Update

⚠️ **NOT OPTIONAL — runs after every feature implementation.**

| Situation | Action |
|-----------|--------|
| Task just implemented | Mark `[x]` in active plan file immediately |
| Feature fully done | Mark all `[x]`, move to `archive/`, pull next from `backlog/` |
| Bug filed | Create `plan/bugs/fix-{description}.md` |
| Bug fixed | Move bug file from `bugs/` → `archive/` |
| Partial implementation | Mark only completed sub-tasks `[x]`, leave rest `[ ]` |

Rules:
- Resolve all files in `plan/bugs/` before pulling next backlog item
- Update `plan/roadmap.md` after every execution
- Never leave a completed task marked `[ ]`

---

## Step 6: Validation

- Check file structure matches architecture spec
- Verify consistency of `agent-request.json` and `apps/orchestra.md`
- No `unwrap()` / `expect()` in Rust production paths
- No hardcoded secrets anywhere

---

## Step 7: Post-Execution Saves (Required)

After every execution, in this order:

1. Update `apps/orchestra.md` (append all new/modified files, mark features done)
2. Update `agent-memory.json` (save session state, last instruction, status)
3. Mark completed tasks `[x]` in active plan file
4. If feature fully done: move to `archive/`, pull next from `backlog/`, update `roadmap.md`
5. Save `agent-request.json`

---

## Step 8: Output Format

```
[STATUS]  Processing
[ACTION]  {action taken}
[DOCKER]  {list of Docker files generated}
[INDEX]   apps/orchestra.md updated (+N files)
[MEMORY]  agent-memory.json saved
[RESULT]  {summary of results}
```
