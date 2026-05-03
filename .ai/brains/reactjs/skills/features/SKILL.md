| Name | Description |
|------|-------------|
| features | Use when creating or scaffolding a business domain feature folder under src/features/. Walks through deciding if a feature is needed, scaffolding the folder, writing the store, hook, and barrel export. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Skill: Scaffolding a Feature

A feature is a self-contained business domain. This skill guides you from decision to working scaffold in 4 steps.

---

> **Navigation:** [← orchestra](../orchestra.md)


## Step 1 — Decide if a feature folder is needed

```
Does the domain logic...
  ├─ Span 2+ pages?                    → YES → use features/
  ├─ Have its own Zustand state?       → YES → use features/
  ├─ Have shared components/hooks
  │  used across pages?                → YES → use features/
  └─ Live only on one page?            → NO  → use pages/{page}/parts/ and pages/{page}/hooks/
```

If only one page uses it, do NOT create a feature folder. Co-locate in the page instead.

---

## Step 2 — Scaffold the folder

Minimal scaffold (no service layer):

```
src/features/{name}/
├── components/
│   └── {Name}Card.tsx        ← or whatever the primary UI is
├── hooks/
│   └── use{Name}.ts
├── store/
│   └── use{Name}Store.ts
├── types/
│   └── {name}.types.ts
└── index.ts
```

With service layer (when domain has complex API logic):

```
src/features/{name}/
├── components/
├── hooks/
├── store/
├── types/
├── services/
│   └── {name}.service.ts
└── index.ts
```

---

## Step 3 — Implement each layer

### Types first

```ts
// src/features/file-upload/types/file-upload.types.ts
export interface TUploadedFile {
  id: string
  name: string
  url: string
  size: number
  mimeType: string
  uploadedAt: string
}

export interface TUploadPayload {
  file: File
  folderId?: string
}
```

### Store

```ts
// src/features/file-upload/store/useFileUploadStore.ts
import { create } from 'zustand'
import type { TUploadedFile } from '../types/file-upload.types'

interface FileUploadState {
  uploading: boolean
  progress: number
  recentFiles: TUploadedFile[]
  setUploading: (v: boolean) => void
  setProgress: (v: number) => void
  addFile: (file: TUploadedFile) => void
  reset: () => void
}

export const useFileUploadStore = create<FileUploadState>((set) => ({
  uploading: false,
  progress: 0,
  recentFiles: [],
  setUploading: (uploading) => set({ uploading }),
  setProgress: (progress) => set({ progress }),
  addFile: (file) => set((s) => ({ recentFiles: [file, ...s.recentFiles] })),
  reset: () => set({ uploading: false, progress: 0 }),
}))
```

### Hook

```ts
// src/features/file-upload/hooks/useFileUpload.ts
import { createResourceService } from '@/services/resource.service'
import { useFileUploadStore } from '../store/useFileUploadStore'
import type { TUploadPayload } from '../types/file-upload.types'

const service = createResourceService('/files')

export function useFileUpload() {
  const { setUploading, setProgress, addFile, reset } = useFileUploadStore()

  async function upload({ file, folderId }: TUploadPayload) {
    setUploading(true)
    setProgress(0)
    try {
      const formData = new FormData()
      formData.append('file', file)
      if (folderId) formData.append('folderId', folderId)
      const res = await service.add(formData)
      if (res?.data) addFile(res.data)
      return res
    } finally {
      reset()
    }
  }

  return { upload }
}
```

### Component

```tsx
// src/features/file-upload/components/UploadButton.tsx
import { Button } from '@/components/ui/button'
import { useFileUpload } from '../hooks/useFileUpload'
import { useFileUploadStore } from '../store/useFileUploadStore'

export function UploadButton() {
  const { upload } = useFileUpload()
  const { uploading, progress } = useFileUploadStore()

  function handleChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (file) upload({ file })
  }

  return (
    <Button asChild disabled={uploading}>
      <label>
        {uploading ? `Uploading ${progress}%` : 'Upload File'}
        <input type="file" className="hidden" onChange={handleChange} />
      </label>
    </Button>
  )
}
```

### Barrel export

```ts
// src/features/file-upload/index.ts
export { UploadButton } from './components/UploadButton'
export { useFileUpload } from './hooks/useFileUpload'
export { useFileUploadStore } from './store/useFileUploadStore'
export type { TUploadedFile, TUploadPayload } from './types/file-upload.types'
```

---

## Step 4 — Use in a page

```tsx
// src/pages/storage/StoragePage.tsx
import { UploadButton, useFileUploadStore } from '@/features/file-upload'

export function StoragePage() {
  const { recentFiles } = useFileUploadStore()

  return (
    <div>
      <UploadButton />
      <ul>
        {recentFiles.map((f) => (
          <li key={f.id}>{f.name}</li>
        ))}
      </ul>
    </div>
  )
}
```

Pages import ONLY from the barrel — never from internal paths.

---

## Common Feature Examples

| Feature | Store holds | Primary hook | Primary component |
|---------|------------|--------------|------------------|
| `auth` | `currentUser`, `token`, `isAuthenticated` | `useAuth` | `LoginForm` |
| `file-upload` | `uploading`, `progress`, `recentFiles` | `useFileUpload` | `UploadButton` |
| `workspace` | `activeWorkspace`, `workspaceList` | `useWorkspace` | `WorkspaceSwitcher` |
| `notification` | `notifications`, `unreadCount` | `useNotification` | `NotificationBell` |
| `billing` | `plan`, `usage`, `invoices` | `useBilling` | `PlanCard` |

---

## ✅ Do

- ✅ Create `index.ts` before writing any code — define the public API first
- ✅ Types first, then store, then hooks, then components
- ✅ Import the feature in pages only via `@/features/{name}`
- ✅ Keep the feature store scoped — only domain data, not global app state
- ✅ Use `src/services/resource.service` inside feature hooks — not directly in components

## ❌ Don't

- ❌ Don't create a feature for logic used by exactly one page
- ❌ Don't cross-import between features (e.g. `features/billing` → `features/auth`)
- ❌ Don't skip `index.ts` — pages must never reach into internal feature paths
- ❌ Don't put fetch logic inside feature components — use a hook
- ❌ Don't place domain types in `src/types/` if they're only used inside this feature

---

## Verification Checklist

- [ ] Feature folder is `kebab-case` under `src/features/`
- [ ] `index.ts` exists and lists all public exports explicitly
- [ ] Types defined in `features/{name}/types/` — not in `src/types/`
- [ ] Store owns only domain data — no global app state inside feature store
- [ ] Hook contains all fetch/mutation logic — components are presentational
- [ ] Pages import only via `@/features/{name}` barrel — no internal path imports
- [ ] No cross-feature imports — shared data goes through `src/stores/`
