# Design System

## Active Config

| Key      | Value  |
| -------- | ------ |
| platform | web    |
| theme    | fusion |

---

## Platform Reference Map

### When task relates to **web**

Use the following references:

- **DESIGN.md** - `./web/fusion/DESIGN.md`
- **Token** - `./web/fusion/design-token.json`
- **CSS Variables** - `./web/fusion/variable.css`
- **Tailwind** - `./web/fusion/tailwind.css`
- **Atomic templates** - `./web/fusion/atomic/` ( load on demand )
- **Examples** - `./web/fusion/examples/` ( load on demand )

> All web tasks (components, pages, UI, styling) must reference
> the paths above. Do not use mobile tokens for web tasks.

---

### When task relates to **mobile**

Use the following references:

- **DESIGN.md** - `./mobile/fusion/DESIGN.md`
- **Token** - `./mobile/fusion/design-token.json`
- **CSS Variables** - `./mobile/fusion/variable.css`
- **Tailwind** - `./mobile/fusion/tailwind.css`
- **Atomic templates** - `./mobile/fusion/atomic/` ( load on demand )
- **Examples** - `./mobile/fusion/examples/` ( load on demand )

> All mobile tasks (React Native, native screens, app UI)
> must reference the paths above. Do not use web tokens for
> mobile tasks.

---

## Switch Theme

To switch active theme, update the **Active Config** table above.
All reference paths below will resolve accordingly.

### Available themes

| Platform | Theme    | Path               | Status    |
| -------- | -------- | ------------------ | --------- |
| web      | fusion   | `./web/fusion/`    | / active  |
| web      | tactical | `./web/tactical/`  | available |
| mobile   | fusion   | `./mobile/fusion/` | / active  |
| mobile   | custom   | `./mobile/custom/` | available |

---

## Folder Structure (per theme)

Each theme folder contains:

```text
[platform]/[theme]/
├── DESIGN.md           - always load
├── tailwind.css        - always load
├── variable.css        - always load
├── design-token.json   - always load
├── atomic/             - load on demand only
└── examples/           - load on demand only
```

---

## Rules

1. Always check **Active Config** first before resolving any path.
2. If task is ambiguous (no platform context), default to `web`.
3. Never mix web tokens into mobile tasks, or vice versa.
4. `DESIGN.md`, `tailwind.css`, `variable.css`, `design-token.json`
   - load immediately when starting any UI task.
5. `/atomic` - load only when task needs a base component snippet
   or asks explicitly about component structure.
6. `/examples` - load only when task needs pattern reference,
   usage guidance, or asks "how do I implement X".
7. Never preload `/atomic` or `/examples` speculatively -
   only load when clearly needed to avoid wasting context.

## Enforcement

| Stage | Rule |
|-------|------|
| Colors | Token only — no hardcoded hex |
| Typography | Font family and size from token spec |
| Spacing | Use spacing scale from token |
| Border radius | Use values from token |
| Icons | Use the designated icon library |

**Forbidden:** hardcoded hex (`#ffffff`, `rgb(...)`), arbitrary pixel values, gradients not in spec, generating UI without loading tokens first.

**Accessibility:** contrast ratio min 4.5:1 (WCAG AA) · all interactive elements need focus state · ARIA labels on icon-only buttons · semantic HTML / Flutter widgets.

## Validation Checklist (before marking UI task complete)

- [ ] All colors use tokens/CSS variables
- [ ] Typography follows the design spec
- [ ] Spacing is consistent using the scale
- [ ] Dark mode (web) works via CSS variable swap
- [ ] Contrast ratio meets WCAG AA
- [ ] Responsive across all breakpoints
