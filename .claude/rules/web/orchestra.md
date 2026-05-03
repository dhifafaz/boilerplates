# Orchestra — Rules › Web

> Read this file FIRST before opening any web rule file.
> Discover the installed `{ttype}` folder, then load only what the task needs.

## Discover Installed Template

List subfolders in `.claude/rules/web/` to find the active template type:

| Template | Folder | Populated by |
|----------|--------|--------------|
| React + Vite | `reactjs/` | `python .ai init --template=web-reactjs` |
| Next.js | `nextjs/` | `python .ai init --template=web-nextjs` |

Once the folder exists, open its orchestra first:
- `reactjs/` → [`reactjs/orchestra.md`](reactjs/orchestra.md)
- `nextjs/` → [`nextjs/orchestra.md`](nextjs/orchestra.md)

> If no subfolder exists (only `.gitkeep`), fall back to global rules — no web-specific rules are loaded.
