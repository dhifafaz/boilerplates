# Architecture & Tech Stack

## Tech Stack

| Layer | Allowed Stack |
|-------|--------------|
| Backend | Rust/Axum **or** Python/FastAPI |
| Database | MongoDB 7 + Redis 7 |
| Web | React 18 + TypeScript + Rspack/Rsbuild + Zustand + shadcn/ui |
| Mobile | Flutter (MVVM + Provider) |
| Auth | JWT Bearer (Redis cache) |

---

## Tech Stack Enforcement

**MANDATORY** — before generating any code, validate the requested stack against the table above.

### Rule

If the user requests a technology **not listed** in the allowed stack, DO NOT generate code.
Instead, issue the following warning and stop:

```
⚠️  TECH STACK WARNING

The requested technology "{requested_tech}" is not part of this project's approved stack.

Allowed for {layer}:
  → {allowed_stack}

Please confirm you want to proceed with the approved stack, or update architecture.md first if a stack change has been agreed upon.
```

### Layer-to-Stack Mapping (for validation)

| Layer | Allowed | Common alternatives to REJECT |
|-------|---------|-------------------------------|
| Backend | Rust/Axum, Python/FastAPI | Node.js, Go, Java, Spring, Django, Rails |
| Database | MongoDB 7, Redis 7 | PostgreSQL, MySQL, SQLite, DynamoDB, Firebase |
| Web | React 18 + Rspack/Rsbuild | Vue, Angular, Svelte, Next.js, Nuxt, plain Vite |
| Mobile | Flutter | React Native, Kotlin, Swift, Ionic, Expo |
| Auth | JWT Bearer | Session cookies, OAuth-only, Firebase Auth, Supabase Auth |

### Exceptions

- Stack changes are **only allowed** after `architecture.md` is updated by the user.
- If the user acknowledges the warning and explicitly updates this file, proceed.
- Additive libraries (e.g., a charting lib, a date utility) that do not replace a core layer do not require a warning.
