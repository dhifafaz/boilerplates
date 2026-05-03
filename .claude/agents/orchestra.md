# Orchestra

## Before Loading Any Context

Classify task first:
- Micro (typo, rename, 1-line fix) â†’ no context load, just do it
- Small (single file change) â†’ load only relevant skill
- Medium (feature, multi-file) â†’ load domain orchestra â†’ skill â†’ rules
- Large (new feature cross-platform) â†’ full context load + parallelize agents


## Routing

## When to Parallelize

## Never
- Spawn subagent untuk task Micro atau Small
- Parallelize task yang sequential (ada dependency antar step)
- Mulai implementasi sebelum orchestra stack yang dipilih dibaca
- Load lebih banyak context setelah cukup untuk menyelesaikan task

## Planning & Sprint

- `/setup-plan` tersedia sebagai slash command
- Review sprint / update backlog?
  â†’ Read: .claude/rules/plan/sprint-planning.md
  â†’ Read: plan/01-sprint-planning.md
  â†’ Read: plan/00-blueprint.md
- Cek active sprint?
  â†’ Read: plan/active/

# Efficiency Rules
- Read orchestra.md/index per domain BEFORE loading any detail file
- Load skills/rules ONLY when task matches
- Load docs (api-spec, db-schema) ONLY when task touches API or DB
- If task is small (1 file fix, typo, rename) â†’ skip all context loading
- STOP loading more context once enough to complete the task
- NEVER load design/* unless task is UI-related
- NEVER load plan/* unless task is planning-related