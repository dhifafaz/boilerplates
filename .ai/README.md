# .ai — AI Agent CLI

Manages AI coding-agent sessions **and** scaffolds application stacks from templates. All tooling lives here — no separate builder directory needed.

Entry point: `python .ai <command>` (from repo root). Run without arguments for the interactive wizard.

Session state is persisted in `.ai-session.json` (active) and `.ai-sessions.json` (history) — both gitignored.

---

## First-time Setup

If you have just cloned the repo, run the following **once** before using the CLI:

### 1. Verify Python 3.9+

```bash
python --version   # must be 3.9 or newer
```

Download from https://www.python.org/downloads/ if not installed.

### 2. Install CLI dependencies

From the **repo root** (not from inside `.ai/`):

```bash
pip install -r .ai/requirements.txt
```

> Optional — use a virtual environment:
>
> ```bash
> python -m venv .venv
>
> # Windows
> .venv\Scripts\activate
>
> # macOS / Linux
> source .venv/bin/activate
>
> pip install -r .ai/requirements.txt
> ```

### 3. Run the CLI

```bash
python .ai               # interactive wizard
python .ai open claude   # open a Claude session directly
```

> **Troubleshooting**: If you see `ModuleNotFoundError: No module named 'questionary'` or `rich`, step 2 was not completed — or the virtual environment is not activated.

---

## Interactive Wizard

```bash
python .ai
```

Arrow-key menu. `questionary` and `rich` are auto-installed on first run.

| Menu item              | What it does                                           |
| ---------------------- | ------------------------------------------------------ |
| Open AI Session        | Pick an AI and start an embedded chat session          |
| Resume Session         | Reopen a previous session from history                 |
| Close AI Session       | Terminate the active session                           |
| Hydrate                | Load project rules & context into the active AI        |
| Plan Management        | Blueprint, sprint planning, feature & bug plan sub-menu |
| **Scaffold**           | **App scaffolding & AI brains sub-menu**               |
| Atomize                | Slice a Figma design into web or mobile design catalog |
| **Switch Theme**       | **Convert design-token.json → variables.css for an app in apps/** |
| Execute Custom Command | Open embedded chat for the active AI                   |
| Settings               | Language selection                                     |

### Scaffold sub-menu

| Option                   | What it does                                              |
| ------------------------ | --------------------------------------------------------- |
| List Templates           | Print available local & remote templates                  |
| Init App                 | Download & scaffold app from `templates.json`             |
| Init Skills              | Install skills only → `.claude/skills/<platform>/<type>/` |
| Init Rules               | Install rules only → `.claude/rules/<platform>/<type>/`   |
| Init Design System       | Install design system → `design/<platform>/<theme>/`      |
| Setup App                | Run dependency install for an existing app in `apps/`     |
| Run App                  | Start the dev server for an app in `apps/`                |

---

## CLI Commands

### Session management

```bash
python .ai open <ai> [title]      # Start session (claude, openclaude, codex, gemini, copilot)
python .ai close                  # Close active session
python .ai hydrate                # Load project context (.claude/rules/ + CLAUDE.md)
python .ai execute "<prompt>"     # Send custom prompt to active AI
```

### Plan management

```bash
python .ai setup plan                              # Quick-start: blueprint + sprint planning + changelogs
python .ai create blueprint                        # Create plan/00-blueprint.md
python .ai edit   blueprint                        # Update plan/00-blueprint.md
python .ai create feat <name>                      # Scaffold plan/active/feat-<name>/ folder
python .ai revise feat <name> <overview|web|backend|mobile>
python .ai create bug <name>                       # Scaffold plan/bugs/fix-<name>.md
python .ai edit   bug <name>                       # Update plan/bugs/fix-<name>.md
```

### Design system

```bash
python .ai atomize <figma_url> for <web|mobile>    # Figma → design catalog
python .ai switch theme                            # Convert design-token.json → variables.css (interactive)
```

#### Switch Theme

Converts `.ai/design-systems/web/<type>/design-token.json` directly into `variables.css` inside an initialized app in `apps/`.

```bash
python .ai switch theme
# → Select design system: tactical | fusion
# → Select app folder (must already exist in apps/)
# → variables.css is overwritten with generated CSS
```

| Design System | Font       | Palette style         |
|---------------|------------|-----------------------|
| `fusion`      | Inter      | Light-native (50=white) |
| `tactical`    | Montserrat | Dark-native (50=near-black) |

Both systems generate a `:root { }` block (light mode) and a `.dark { }` block (dark mode overrides).

If the target app does not exist in `apps/` or has no `variables.css`, an error is shown with instructions.

### Scaffold — apps & AI brains

```bash
# List templates
python .ai list

# Scaffold base-project / boilerplate
python .ai init
python .ai init --fullstack                        # Wizard for all 3 platforms
python .ai init --template=web-reactjs --stack=fe  # Direct single-stack
python .ai init --be=be-python --fe=web-reactjs --mobile=mobile-flutter  # Direct fullstack

# Install skills/rules only (no app scaffolding)
python .ai init-skills                             # Interactive wizard
python .ai init-skills --template=web-reactjs      # Direct → .claude/skills/web/reactjs/
python .ai init-rules                              # Interactive wizard
python .ai init-rules  --template=be-python        # Direct → .claude/rules/backend/python/

# App lifecycle
python .ai setup <app-name>                        # Install dependencies for apps/<name>
python .ai run   <app-name>                        # Start dev server for apps/<name>
```

---

## Template System

### Local templates

Local starter templates live in `.ai/boilerplates/<name>/`. Used as a fallback if remote templates are unavailable.

| Template         | Stack    | Description                                   |
| ---------------- | -------- | --------------------------------------------- |
| `be-python`      | Backend  | Python · FastAPI + SQLAlchemy + MongoDB       |
| `be-rust`        | Backend  | Rust · Axum + Tokio                           |
| `web-reactjs`    | Frontend | React 18 + TypeScript + Tailwind + shadcn/ui  |
| `web-nextjs`     | Frontend | Next.js + TypeScript + Tailwind               |
| `mobile-flutter` | Mobile   | Flutter + Material Design 3 + Provider (MVVM) |

Frontend templates automatically run `npm install --force` after copying.

### Remote templates

Defined in `.ai/templates.json`. Each entry has `path`, `skills`, and `rules` URLs:

```json
{
  "web": [{ "name": "web-reactjs", "description": "...", "path": "<url>", "skills": "<url>", "rules": "<url>" }],
  "backend": [...],
  "mobile": [...]
}
```

URLs in `templates.json` always point to `master` — edit the file directly to change a branch or path.

### Skills & Rules auto-install

When a template is initialized, `init` looks for matching brains in `.ai/brains/<template-type>/` and copies them into `.claude/`:

| Template         | Template type | Skills source                     | Skills target                    |
| ---------------- | ------------- | --------------------------------- | -------------------------------- |
| `web-reactjs`    | `reactjs`     | `brains/reactjs/skills/` | `.claude/skills/web/reactjs/`    |
| `web-nextjs`     | `nextjs`      | `brains/nextjs/skills/`  | `.claude/skills/web/nextjs/`     |
| `be-python`      | `python`      | `brains/python/skills/`  | `.claude/skills/backend/python/` |
| `be-rust`        | `rust`        | `brains/rust/skills/`    | `.claude/skills/backend/rust/`   |
| `mobile-flutter` | `flutter`     | `brains/flutter/skills/` | `.claude/skills/mobile/flutter/` |

Same pattern applies for `rules/` → `.claude/rules/{web|backend|mobile}/{type}/`.

Existing files are never overwritten — a warning is printed instead.

Use `init-skills` or `init-rules` to install brains independently, without scaffolding an app.

### `brains/` structure

```
brains/
├── reactjs/
│   ├── skills/      ← web skills → installed to .claude/skills/web/reactjs/
│   │   ├── orchestra.md
│   │   ├── design-system/SKILL.md
│   │   ├── switch-theme/SKILL.md   ← theme switching guide
│   │   └── ...
│   └── rules/       ← web rules → installed to .claude/rules/web/reactjs/
│       ├── orchestra.md
│       ├── design-system/RULE.md
│       ├── switch-theme/RULE.md    ← theme switching enforcement
│       └── ...
├── nextjs/
├── python/
├── rust/
└── flutter/
```

Every `skills/` and `rules/` subfolder **must contain an `orchestra.md`** — the AI reads it first to decide which file to load. When adding a new skill or rule file, update `orchestra.md` immediately.

---

## Output Directories

| Stack flag       | Default output dir |
| ---------------- | ------------------ |
| `--stack=be`     | `apps/be-svc`      |
| `--stack=fe`     | `apps/web`         |
| `--stack=mobile` | `apps/mobile`      |

---

## Dev Commands (inside generated apps/)

### Backend — Rust (`apps/be-svc/`)

```bash
cargo build --release
cargo run
cargo test
cargo clippy
```

### Backend — Python (`apps/be-svc/`)

```bash
pip install -r requirements.txt
uvicorn main:app --reload
pytest
```

### Frontend — React/TypeScript (`apps/web/`)

```bash
npm install
npm run dev
npm run build:prod
npm run lint
npm run type-check
```

### Mobile — Flutter (`apps/mobile/`)

```bash
flutter pub get
flutter run
flutter test
```

### Full Stack via Docker

```bash
cd deploy
docker compose up -d   # BE (8080) · Web (80) · MongoDB (27017) · Redis (6379)
```

---

## Session Management

Every `open` creates a session entry in `.ai-sessions.json`:

| Field          | Description                                 |
| -------------- | ------------------------------------------- |
| `id`           | Timestamp + UUID (`20260421_143012_a1b2c3`) |
| `ai`           | AI name                                     |
| `started_at`   | ISO-8601 timestamp                          |
| `last_used_at` | Updated on every command                    |
| `prompts`      | Last 200 chars of each prompt               |
| `status`       | `active` or `closed`                        |

---

## Supported AIs

| Name         | Binary   | Notes                                   |
| ------------ | -------- | --------------------------------------- |
| `claude`     | `claude` | Claude Code CLI                         |
| `openclaude` | `claude` | Alias                                   |
| `codex`      | `codex`  | OpenAI Codex CLI                        |
| `gemini`     | `gemini` | Google Gemini CLI                       |
| `copilot`    | `gh`     | GitHub Copilot via `gh copilot suggest` |

---

## Prerequisites

| Requirement             | Version                |
| ----------------------- | ---------------------- |
| Python                  | 3.9+ (this CLI)        |
| Rust                    | 1.78+ (Rust backend)   |
| Python                  | 3.10+ (Python backend) |
| Node.js                 | 20+ (web frontend)     |
| Flutter                 | 3.22+ (mobile)         |
| MongoDB                 | 7+                     |
| Redis                   | 7+                     |
| Docker & Docker Compose | optional               |

`questionary` and `rich` are auto-installed on first run.

---

## State Files

| File                | Purpose                              |
| ------------------- | ------------------------------------ |
| `.ai-session.json`  | Active session (AI name, session ID) |
| `.ai-sessions.json` | Full history of all sessions         |
| `.ai-config.json`   | Language setting                     |

All state files are gitignored. Delete `.ai-session.json` manually if a session becomes stale after a machine restart.
