| Name | Description |
|------|-------------|
| form | Mandatory rules for building forms across the entire project. Covers React Hook Form, Yup validation, and shadcn/ui Form components. All forms must follow this standard without exception. |

> **Navigation:** [← orchestra](../orchestra.md) · **How-to:** [form/SKILL.md](../../skills/form/SKILL.md)

---

## Form Framework & Library

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Use `react-hook-form` for all form state | `useState` for field values |
| Use `yup` + `yupResolver` exclusively | Zod, Valibot, or any other validation lib |
| Wrap all fields in shadcn/ui `<Form />` | `register()` without `<Form />` wrapper |
| Always set `noValidate` on `<form>` | Removing `noValidate` |
| Always define `defaultValues` for every field | Omitting `defaultValues` |

---

## Form Layout

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Use Tailwind `grid grid-cols-* gap-*` for multi-field layout | `flex flex-col` for multi-column forms |
| Default: `grid grid-cols-1 gap-4` | Individual `w-1/2`, `w-full` per field |
| Two-col: `grid grid-cols-1 sm:grid-cols-2 gap-4` | Hardcoded `margin`/`padding` between fields |
| Three-col: `grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4` | Multi-field form with no layout wrapper |
| Full-width field: `col-span-full` or `sm:col-span-2` | |
| Textarea always full width | |

---

## Label & Spacing

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Always use `<FormLabel>` — never plain `<label>` | Plain `<label>` (loses error color + htmlFor wiring) |
| Default `<FormItem>` spacing: `space-y-2` — do not reduce | Spacing below `space-y-1.5` on vertical fields |
| Compact/dense forms only: `space-y-1.5` | Manual `mb-*`/`mt-*` on `<FormLabel>` |
| Horizontal fields (Checkbox, Switch): `space-y-0` | |
| `<FormMessage />` immediately after `<FormControl>` | |

---

## Schema

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Define schema outside component in `.schema.ts` file | Schema inside component body |
| Single-page schema → `src/pages/{page}/{name}.schema.ts` | Schema in `utils/` or `types/` |
| Shared schema → `src/schemas/{name}.schema.ts` | Manual type definition — always use `yup.InferType<>` |
| Always close schema with `.required()` | Sharing one schema across forms with very different fields |
| Infer type: `type TFormValues = yup.InferType<typeof schema>` | |
| Field names in schema must match `name` attribute exactly | |

---

## Validation Messages

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Specific, descriptive message per rule | Generic `'Required'`, `'Invalid'`, `'Error'` |
| Include limit in length messages: `'Min 8 characters'` | Exposing technical messages: `'yup validation failed'` |
| Name the field: `'Email is required'` | Same message hardcoded across multiple schema files |
| Store repeated messages in a constants file | |

---

## Error Handling

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Wrap `onSubmit` in `try-catch` | No `try-catch` on submission |
| Server/API errors → `<Alert />` at top of form | Server errors inside `<FormMessage />` |
| Field errors → `<FormMessage />` inline | Empty `catch {}` block |
| Use API response message; fallback to constant | Hardcoding `'Something went wrong'` in catch |
| Clear server error state when user edits again | |

---

## Submit Handling

| ✅ Rule | ❌ Forbidden |
|--------|------------|
| Use `form.handleSubmit(onSubmit)` on `onSubmit` prop | Calling `onSubmit` directly without `handleSubmit` |
| Use `form.formState.isSubmitting` for loading state | Separate `isLoading` state |
| Disable submit button while `isSubmitting` is `true` | Submit button active during submission |
| Show loading indicator on submit button | No loading feedback |

---

## Additional Notes

- `yupResolver` from `@hookform/resolvers/yup` must always be passed to `useForm({ resolver: yupResolver(schema) })`.
- For multi-step forms, each step must have its own schema and its own `useForm()` instance.
- Never call `form.reset()` without passing the correct `defaultValues`.
