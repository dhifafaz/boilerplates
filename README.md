# vibe-fs

A **blueprint repository** for a full-stack application platform. Contains planning docs, design tokens, AI agent configurations, and a scaffolding system — actual application code is generated into `./apps/` via the `.ai` CLI.

---

## Quick Start (No `.ai` CLI)

If you are not using the `.ai` wrapper, use Claude Code directly with the prompts or slash commands below. Follow this order per work cycle.

---

### Step 1 — Setup Plan (First Time / New Project)

Run the following slash command and follow the form:

```
/setup-plan
```

Claude will run 3 phases:
1. **Intake** — fill in a short form (project, target users, features, backend preference)
2. **Refine** — Claude polishes the brief and shows a summary for confirmation
3. **Execute** — after you type `CONFIRM`, Claude creates:
   - `plan/00-blueprint.md` — non-technical project overview
   - `plan/01-sprint-planning.md` — sprint planning document

---

### Step 2 — Create a Feature Plan

After the sprint plan exists, ask Claude to scaffold a plan folder for the first feature:

```
Create a plan for feature <feature-name>. Create folder plan/active/feat-<name>/
with files overview.md, web.md, backend.md, and mobile.md.
Align with the existing blueprint and sprint plan.
```

> If only one platform is active (e.g. web only): `"this project is web-only, skip backend.md and mobile.md"`

---

### Step 3 — Init Project (Scaffold First Code)

After the plan is ready, ask Claude to generate the initial boilerplate:

```
/init-project
```

Or manually:

```
Setup initial project for <web|backend|mobile>.
Read plan/active/feat-<name>/overview.md and
.claude/rules/orchestra.md before starting.
```

---

### Step 4 — Execute a Feature

Use this prompt whenever you want to implement a feature from the plan. State the platform and feature name clearly.

#### Backend

```
Implement feat-<name> for backend.
Read plan/active/feat-<name>/backend.md,
.claude/rules/orchestra.md, .claude/rules/api.md,
and .claude/rules/database.md before starting.
```

#### Web (Frontend)

```
Implement feat-<name> for web.
Read plan/active/feat-<name>/web.md,
.claude/rules/orchestra.md, and design/tokens-web.json
before generating any UI.
```

#### Mobile (Flutter)

```
Implement feat-<name> for mobile.
Read plan/active/feat-<name>/mobile.md,
.claude/rules/orchestra.md, and design/tokens-mobile.json
before starting.
```

> After completing each sub-task, Claude must: tick the checkbox in the plan file, and append a changelog entry to `plan/changelog/<platform>.md`.

---

### Step 5 — Switch Design System Theme

To apply a design system theme (Tactical or Fusion) to an initialized app:

```bash
python .ai switch theme
```

Or interactively via the wizard:

```bash
python .ai
# → Switch Theme — apply design-system tokens to app variables.css
```

This converts `.ai/design-systems/web/<type>/design-token.json` → `src/styles/variables.css` inside the selected app.

| Design System | Font       | Palette     |
|---------------|------------|-------------|
| `fusion`      | Inter      | Light-native |
| `tactical`    | Montserrat | Dark-native  |

---

### Step 6 — Generate UI / Screen

To generate a new page or UI component:

```
/generate-screen
```

Or manually:

```
Generate screen <screen-name> for <web|mobile>.
Read design/tokens-<web|mobile>.json and
.claude/skills/<platform>/orchestra.md before starting.
Do not hardcode colors — use design tokens.
```

For smaller UI components (not full screens):

```
/generate-ui
```

---

### Step 7 — Generate API

To add or modify an API endpoint:

```
/generate-api
```

Or manually:

```
Add endpoint <endpoint-name> for resource <name>.
Read .claude/rules/api.md and plan/active/feat-<name>/backend.md.
Register the new endpoint in the Endpoint Registry in api.md when done.
```

---

### Step 8 — Sync Types (Web ↔ Backend)

After the backend changes, sync DTO/types to the frontend:

```
/sync-types
```

---

### Step 9 — Code Review

After a feature is complete or before merging:

```
/review
```

Or request a specific review:

```
Review implementation of feat-<name> in <apps/web|apps/be|apps/mobile>.
Focus on: security, naming conventions, and compliance with
.claude/rules/orchestra.md.
```

---

### Step 10 — Fix a Bug

When there is an active bug in `plan/bugs/`:

```
/fix-issue
```

Or manually:

```
Fix bug from plan/bugs/fix-<name>.md.
Read the file first, identify root cause before coding.
```

> Bugs in `plan/bugs/` must be resolved before picking up new backlog items.

---

### Step 11 — Testing

Generate or run the test suite:

```
/test-suite
```

Or:

```
Write unit tests for <module/file>.
Read the implementation first, then write tests covering happy path and edge cases.
```

---

### Step 12 — Docker & Deploy

Setup Docker Compose for the full stack:

```
/dockerize
```

Deploy to a target environment:

```
/deploy
```

---

### Slash Command Reference

| Command | Category | Purpose |
|---------|----------|---------|
| `/setup-plan` | Planning | Setup blueprint + sprint planning (new project) |
| `/add-sprint` | Planning | Add a new sprint to an existing sprint plan |
| `/init-project` | Planning | Scaffold initial boilerplate per platform |
| `/generate-screen` | Code Gen | Generate a new page/screen (Flutter MVVM) |
| `/generate-ui` | Code Gen | Generate a reusable React/Next.js UI component |
| `/generate-api` | Code Gen | Generate a new backend API endpoint (Rust or Python) |
| `/sync-types` | Code Gen | Sync types/DTO: backend → TypeScript (FE) + Dart (Mobile) |
| `/review` | Quality | Structured code review before merging |
| `/fix-issue` | Quality | Investigate & fix a bug from `plan/bugs/` |
| `/test-suite` | Quality | Generate unit & integration tests |
| `/dockerize` | Ops | Generate or refine Dockerfile / docker-compose |
| `/deploy` | Ops | Deploy to target environment |

---

### Tips

- Always specify the feature name and platform in every prompt so Claude does not mix scopes.
- If Claude starts coding without reading rules: add `"read .claude/rules/orchestra.md first before starting"`.
- To resume a previous session: `"continue feat-<name>, check plan/active/feat-<name>/ and apps/agent-memory.json"`.
- If only one platform is active, state it explicitly at the start: `"this project is web-only, no backend/mobile"`.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Rust (Axum + Tokio) / Python (FastAPI + SQLAlchemy) |
| Database | MongoDB 7 + Redis 7 |
| Web | React 18 + TypeScript + Zustand + shadcn/ui + Tailwind |
| Mobile | Flutter + Material Design 3 + Provider (MVVM) |
| Auth | JWT Bearer Token |
| Storage | S3-compatible object store |

---

## Scaffolding — Generate Apps

Use the `.ai` CLI to scaffold application stacks into `./apps/`:

```bash
python .ai list                               # List available templates
python .ai init --fullstack                   # Interactive wizard — all stacks
python .ai init --template=be-python --stack=be
python .ai init-skills --template=web-reactjs # Install skills only → .claude/skills/web/
python .ai init-rules  --template=be-python   # Install rules only  → .claude/rules/backend/
```

When a template ships with skills/rules, `init` automatically copies them into `.claude/skills/` and `.claude/rules/` — never inside `apps/`.

See [`.ai/README.md`](./.ai/README.md) for the full CLI reference, template list, and dev commands.

---

## AI Agent System

This repo ships a fully configured Claude Code agent system in `.claude/`:

| Path | Purpose |
|------|---------|
| `.claude/rules/` | Global rules — always loaded (orchestra.md, api.md, database.md…) |
| `.claude/rules/web/` | Web-specific rules — auto-populated on `init web-reactjs/nextjs` |
| `.claude/rules/backend/` | Backend-specific rules — auto-populated on `init be-python/be-rust` |
| `.claude/rules/mobile/` | Mobile-specific rules — auto-populated on `init mobile-flutter` |
| `.claude/skills/web/` | Web implementation guides (auth, layout, data, component-slicing…) |
| `.claude/skills/backend/` | Backend implementation guides — auto-populated on `init be-*` |
| `.claude/skills/mobile/` | Mobile implementation guides — auto-populated on `init mobile-*` |
| `.claude/agents/` | Specialist personas (frontend, backend, mobile, reviewer…) |
| `.claude/commands/` | Slash commands (`/review`, `/fix-issue`, `/generate-screen`…) |
| `.claude/data/` | Reference datasets in markdown format |
| `CLAUDE.md` | Master agent instructions (SSOT for agent behavior) |

**Skills & rules are populated per-platform when a template is initialized.** Template-specific brains live in `.ai/brains/<template-type>/` and are copied into the matching platform folder automatically.

Every `rules/` and `skills/` folder contains an **`orchestra.md`** — an index the AI reads first to understand what each file contains and when to load it. This keeps context lean: the AI reads the orchestra, picks only the relevant file, and never loads the whole folder blindly.

Load order: `CLAUDE.md` → `.claude/rules/orchestra.md` → platform orchestra → specific file(s).

Use the `.ai` CLI to manage AI sessions from the terminal:

```bash
python .ai                                              # Interactive wizard (recommended)
python .ai open claude                                  # Start a session
python .ai hydrate                                      # Load project context into the AI
python .ai setup plan                                   # Create blueprint & sprint planning
python .ai create feat <name>                           # Scaffold a feature plan folder
python .ai revise feat <name> <overview|web|backend|mobile>
python .ai atomize <figma_url> for <web|mobile>         # Figma → design catalog
python .ai switch theme                                 # Apply design tokens → variables.css
python .ai execute "your prompt here"
```

See [`.ai/README.md`](./.ai/README.md) for the full command reference and session management guide.

---

## Project Structure

```text
vibe-fs/
├── .ai/                         # AI Agent CLI — session manager + scaffold tool
│   ├── ai.py                    # Entry point: python .ai <command>
│   ├── templates.json           # Remote template registry (path, skills, rules URLs)
│   ├── boilerplates/            # Local starter templates (copied without network)
│   │   ├── be-python/           # Python / FastAPI + MongoDB
│   │   ├── be-rust/             # Rust / Axum + Tokio
│   │   ├── mobile-flutter/      # Flutter + Material Design 3 + Provider (MVVM)
│   │   ├── web-nextjs/          # Next.js + TypeScript + Tailwind CSS
│   │   └── web-reactjs/         # React 18 + TypeScript + Tailwind CSS + shadcn/ui
│   ├── brains/                  # Per-template skills & rules (installed on init)
│   │   ├── reactjs/             #   web-reactjs → .claude/skills/web/ + rules/web/
│   │   ├── nextjs/              #   web-nextjs  → .claude/skills/web/ + rules/web/
│   │   ├── python/              #   be-python   → .claude/skills/backend/ + rules/backend/
│   │   ├── rust/                #   be-rust     → .claude/skills/backend/ + rules/backend/
│   │   └── flutter/             #   mobile-flutter → .claude/skills/mobile/ + rules/mobile/
│   ├── design-systems/          # Design system sources (Figma exports)
│   │   └── web/
│   │       ├── fusion/          #   Fusion DS — Inter, light-native palette
│   │       │   └── design-token.json
│   │       └── tactical/        #   Tactical DS — Montserrat, dark-native palette
│   │           └── design-token.json
│   ├── README.md                # Full CLI reference (this file)
│   └── requirements.txt
│
├── .claude/                     # AI agent system — rules, skills, personas, commands
│   ├── rules/                   # System Truth — architecture & tech standards
│   │   ├── orchestra.md         # Rule index — read first every session
│   │   ├── web/                 # Web-specific rules (auto-populated on init)
│   │   ├── backend/             # Backend-specific rules (auto-populated on init)
│   │   └── mobile/              # Mobile-specific rules (auto-populated on init)
│   ├── skills/                  # Reusable implementation guides
│   │   ├── orchestra.md         # Skill index — read first
│   │   ├── web/                 # Web skills (auto-populated on init)
│   │   ├── backend/             # Backend skills (auto-populated on init)
│   │   └── mobile/              # Mobile skills (auto-populated on init)
│   ├── agents/                  # Specialist agent personas
│   ├── commands/                # Custom slash commands
│   └── settings.json            # Claude Code permissions & allowed commands
│
├── apps/                        # Generated application code (output of .ai init)
│   ├── agent-request.json       # SSOT — templates, DB type, design system, features
│   ├── agent-memory.json        # Session state persistence for AI agent
│   └── orchestra.md             # File registry — locate files without filesystem scan
│
├── design/                      # Active design system for the project (copied from .ai/design-systems/)
│   ├── tokens-web.json          # Web design tokens (colors, typography, spacing)
│   ├── tokens-mobile.json       # Mobile design tokens (Flutter theme)
│   ├── web/                     # Web component catalogs (atoms.html, etc.), updated by Atomize
│   └── mobile/                  # Mobile component catalogs (atoms.md, etc.), updated by Atomize
│
├── plan/                        # Project management — sprint planning, features, changelog, bugs
│   ├── 00-blueprint.md          # Project overview & core features
│   ├── 01-sprint-planning.md    # Sprint tracking & feature status
│   ├── changelog/               # AI-maintained changelogs per platform
│   │   ├── web.md               #   frontend changes (AI appends after every change)
│   │   ├── backend.md           #   backend changes
│   │   └── mobile.md            #   mobile changes
│   ├── active/                  # In-progress features — each as a folder:
│   │   └── feat-<name>/         #   overview.md · web.md · backend.md · mobile.md
│   ├── backlog/                 # Planned features not yet started
│   ├── bugs/                    # Active bug reports (resolve before new backlog)
│   └── archive/                 # Completed features & fixed bugs (read-only)
│
├── data/                        # Reference & mock datasets for development
├── docs/                        # Project technical documentation
├── CLAUDE.md                    # Master agent instructions & project SOP
└── README.md                    # This file
```

---

## Contributing

1. Branch from `master`
2. Follow conventions in [`.claude/rules/`](./.claude/rules/)
3. Open a PR with a clear description

## License

MIT
