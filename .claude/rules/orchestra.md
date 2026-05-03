# Orchestra — Rules (Global)

> Load this file FIRST before opening any rule file.
> Read the index, pick only what the current task needs. Never load all files blindly.

## Global Rules Index

| File                                     | Load when…                                                                      |
| ---------------------------------------- | ------------------------------------------------------------------------------- |
| [architecture.md](architecture.md)       | **ALWAYS** — validate stack against allowed tech; issue warning if out-of-scope |
| [project-scope.md](project-scope.md)     | **ALWAYS** — understanding features, scope, and boundaries                      |
| [sprint-planning.md](sprint-planning.md) | Before setting up a plan or writing brief (`/setup-plan`)                       |
| [design-system.md](design-system.md)     | **ALWAYS for UI** — any web or mobile visual work                               |
| [api.md](api.md)                         | Creating, updating, or consuming API endpoints                                  |
| [database.md](database.md)               | DB schema changes, queries, migrations, indexing                                |
| [docker.md](docker.md)                   | Docker, docker-compose, deployment, infra setup                                 |

---

## Platform Rules (populated after init)

Open the platform orchestra first — it will guide you to the correct `{ttype}` subfolder.

| Platform | When to load          | Orchestra                                    |
| -------- | --------------------- | -------------------------------------------- |
| Web      | Any frontend web task | [web/orchestra.md](web/orchestra.md)         |
| Backend  | Any backend task      | [backend/orchestra.md](backend/orchestra.md) |
| Mobile   | Any mobile task       | [mobile/orchestra.md](mobile/orchestra.md)   |

> Each platform orchestra lists available `{ttype}` subfolders and links to their specific orchestras.
> If a platform folder has no `{ttype}` subfolder yet (only `.gitkeep`), skip it and rely on global rules.
