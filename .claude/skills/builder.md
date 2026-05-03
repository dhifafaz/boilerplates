---
name: Project Initialization
description: Initializes a new project by creating the base folder structure, boilerplates, skills, rules, and design system manually without relying on the ai.py wrapper.
---

# 🚀 Skill: Project Initialization

This skill is used when the project is still empty and the user wants to initialize the application boilerplate along with its rules, skills, and design system manually (without depending on the `ai.py` script).

## 📋 Workflow

### 1. Capture Intent & Confirm Stack
Before executing any commands, ask the user which stacks they want to initialize.
Use the following format for your question:

```text
**🚀 New Project Setup**

Select the platforms you want to initialize along with their technologies:
- [ ] Web (e.g., Next.js, Vite + React)
- [ ] Backend (e.g., FastAPI, Node.js, Rust Axum)
- [ ] Mobile (e.g., Flutter, React Native)

*Please specify the exact platform, technology, and design system you desire.*
```

**⚠️ WAIT** until the user responds with their selection before proceeding to the execution phase.

---

### 2. Scaffold Execution (Boilerplate)
Use the terminal tool (such as `run_command`) to create folders and run native CLI commands for each selected stack.

1. **Create the parent directory:** Ensure the `apps/` directory exists in the root.
2. **Run CLI inside `apps/`:**
   - **Web:** For example `npx -y create-next-app@latest ./web` or `npm create vite@latest web -- --template react-ts`
   - **Backend:** For example `mkdir backend && cd backend && npm init -y` or setup a python environment.
   - **Mobile:** For example `flutter create mobile`
   
*(Ensure the current working directory (`Cwd`) is correct when running the terminal commands).*

---

### 3. Initialize Skills & Rules (.claude)
In addition to the application source code, you must create the `.claude` structure for the platform selected by the user.

Create the `orchestra.md` file (as the standard index file) in the following directories:
- `.claude/rules/{platform}/orchestra.md`
- `.claude/skills/{platform}/orchestra.md`

*(Replace `{platform}` with `web`, `backend`, or `mobile` depending on the user's choice).*

**Template content for the newly created `orchestra.md`:**
```markdown
# Orchestra — {Platform}

> This is the entry point for rules and skills specific to the {Platform} platform.
> Add reference files here as the project grows.

## Index

| File | Description / When to use |
|------|---------------------------|
| -    | -                         |

```

---

### 4. Initialize Design System (design/)
If the user specifies a design system (e.g., fusion or tactical) for web or mobile:
1. Ensure the `design/` folder exists.
2. Ensure the root config `design/design-system.md` exists.
3. Download/copy the specific design system into the platform and theme subfolder, i.e., `design/{platform}/{theme}/`.

---

### 5. Completion & Next Steps
After all scaffolding processes and rule creations are complete, provide a brief report to the user:

1. **Status:** Detail which `apps/` folders, `rules`/`skills`, and `design` folders were successfully created.
2. **Next Step:** Instruct the user to run the `/setup-plan` command to compile the Blueprint, Sprint Planning, and the first Sprint.

## ⚠️ Important Rules
- **Purely Manual:** Do not attempt to call or rely on the `ai.py` file for setup. You must act as an *engineer* executing commands directly in the terminal.
- **CLAUDE.md Compliance:** Remember that if there is a new platform, you must read the global instructions in `CLAUDE.md` to understand the system standards.
