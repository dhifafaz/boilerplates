# Orchestra — Rules › Mobile

> Read this file FIRST before opening any mobile rule file.
> Discover the installed `{ttype}` folder, then load only what the task needs.

## Discover Installed Template

List subfolders in `.claude/rules/mobile/` to find the active template type:

| Template | Folder | Populated by |
|----------|--------|--------------|
| Flutter | `flutter/` | `python .ai init --template=mobile-flutter` |

Once the folder exists, open its orchestra first:
- `flutter/` → [`flutter/orchestra.md`](flutter/orchestra.md)

> If no subfolder exists (only `.gitkeep`), fall back to global rules — no mobile-specific rules are loaded.
