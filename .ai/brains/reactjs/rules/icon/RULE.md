| Name | Description |
|------|-------------|
| icon | Rules for using icons in application code. Phosphor Web (CSS) is the ONLY allowed icon library. Covers icon rendering, weight variants, svg-code fallback, CDN proxy configurations, and forbidden patterns. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Icon Rules (React / TypeScript / Next.js)

> Always load the companion skill (`skills/icon/SKILL.md`) alongside this rule.

---

> **Navigation:** [← orchestra](../orchestra.md)


## 1. Icon Library Standard

**Only Phosphor Web (CSS) is allowed.** No React icon packages.

| Library                           | Status                                              |
| --------------------------------- | --------------------------------------------------- |
| Phosphor Web CSS (`ph ph-{name}`) | ✅ Required                                         |
| `@phosphor-icons/react`           | ❌ Forbidden                                        |
| `lucide-react`                    | ❌ Forbidden                                        |
| `react-icons`                     | ❌ Forbidden                                        |
| Raw inline SVG in JSX             | ❌ Forbidden (use `svg-code` type via `renderIcon`) |

---

## 2. CSS Setup

Phosphor Web CSS is loaded via `<link>` tags in `index.html` (for Vite/CRA) or custom Document/Layout (for Next.js) — **already included in the boilerplate**. Do NOT re-import in global CSS files or any component file.

```html
<!-- index.html — do not modify, already present -->
<link
  rel="stylesheet"
  type="text/css"
  href="/cdn-assets/icons/@phosphor-icons/regular/style.css"
/>
<link
  rel="stylesheet"
  type="text/css"
  href="/cdn-assets/icons/@phosphor-icons/thin/style.css"
/>
<link
  rel="stylesheet"
  type="text/css"
  href="/cdn-assets/icons/@phosphor-icons/light/style.css"
/>
<link
  rel="stylesheet"
  type="text/css"
  href="/cdn-assets/icons/@phosphor-icons/bold/style.css"
/>
<link
  rel="stylesheet"
  type="text/css"
  href="/cdn-assets/icons/@phosphor-icons/fill/style.css"
/>
<link
  rel="stylesheet"
  type="text/css"
  href="/cdn-assets/icons/@phosphor-icons/duotone/style.css"
/>
```

Icon CSS files are served from **local assets** (`/assets/icons/`) — no CDN dependency.

**Rules:**

- ❌ Never add `@import url("https://unpkg.com/@phosphor-icons/...")` to any CSS file
- ❌ Never import `@phosphor-icons/react` or any JS icon package
- ✅ Icons are globally available as soon as `index.html` loads

---

## 3. Proxy Configuration for CDN Assets

To correctly resolve the `/cdn-assets` path used in your document head, you must configure a reverse proxy in your framework's environment (Vite/Next.js) and in production (Nginx). This ensures requests to `/cdn-assets` are forwarded to the external CDN `https://assets.ebdeskfusion.ai/`.

### Next.js Config (`next.config.mjs` or `next.config.js`)
If you are using Next.js, add the following `rewrites` function to your configuration. This will map the incoming `/cdn-assets/...` requests to the external CDN URL:

```javascript
/** @type {import('next').NextConfig} */
const nextConfig = {
  async rewrites() {
    return [
      {
        source: '/cdn-assets/:path*',
        destination: 'https://assets.ebdeskfusion.ai/:path*',
      },
    ];
  },
};

export default nextConfig;
```

### Vite Config (`vite.config.ts`)
If you are using Vite, add the following proxy configuration inside `server.proxy` for local development. The `rewrite` function strips `/cdn-assets` so the target path is correct:

```typescript
export default defineConfig({
  server: {
    proxy: {
      '/cdn-assets': {
        target: 'https://assets.ebdeskfusion.ai',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/cdn-assets/, '')
      }
    }
  }
});
```

### Nginx Config (`nginx.conf` or equivalent)
Add the following location block to your server configuration for production. The trailing slash on `proxy_pass` automatically rewrites the path:

```nginx
location /cdn-assets/ {
    proxy_pass https://assets.ebdeskfusion.ai/;
    proxy_ssl_server_name on;
    proxy_set_header Host assets.ebdeskfusion.ai;
}
```

---

## 4. Usage Patterns

### Direct `<i>` tag (simple cases)

```tsx
<i className="ph ph-house" aria-hidden="true" />           {/* regular */}
<i className="ph-fill ph-house" aria-hidden="true" />      {/* fill */}
<i className="ph-bold ph-house" aria-hidden="true" />      {/* bold */}
<i className="ph-light ph-house" aria-hidden="true" />     {/* light */}
<i className="ph-duotone ph-house" aria-hidden="true" />   {/* duotone */}
```

Size via Tailwind arbitrary: `text-[16px]` or standard text scale.

### `renderIcon()` utility (config-driven cases)

Use when icon name and type come from menu config or dynamic data:

```tsx
import { renderIcon } from "@/utils/icon-renderer";

renderIcon({ icon: "house" });
renderIcon({ icon: "house", weight: "fill", size: 20 });
renderIcon({ icon: "<svg>...</svg>", iconType: "svg-code" });
```

---

## 5. Weight → CSS Class Mapping

| `weight`            | CSS class prefix | Example output        |
| ------------------- | ---------------- | --------------------- |
| `regular` (default) | `ph`             | `ph ph-house`         |
| `fill`              | `ph-fill`        | `ph-fill ph-house`    |
| `bold`              | `ph-bold`        | `ph-bold ph-house`    |
| `light`             | `ph-light`       | `ph-light ph-house`   |
| `duotone`           | `ph-duotone`     | `ph-duotone ph-house` |

---

## 6. Menu Config Icon Fields

In `app.menu.ts` and `administrator.menu.ts`, icon is defined as:

```ts
icon: 'house',                      // Phosphor icon slug (kebab-case)
additional: {
  iconType: 'phosphor',             // always 'phosphor' unless custom SVG
  iconStyle: 'regular',             // default weight
  iconStyleActive: 'fill',          // weight when nav item is active
}
```

`AppHeader` reads `item.additional.iconStyle` for default and `iconStyleActive` for active state — this is handled in `renderIcon()`.

---

## 7. svg-code Type

Only use `iconType: 'svg-code'` for:

- Brand/logo icons not available in Phosphor
- Custom icons provided by the design team as SVG strings

**Never use `svg-code` for:**

- User-supplied content (XSS risk)
- Icons that exist in Phosphor

---

## ✅ Pre-Submission Checklist

- [ ] No import from `lucide-react`, `@phosphor-icons/react`, or `react-icons`
- [ ] All icons use `<i className="ph{-weight} ph-{name}">` or `renderIcon()`
- [ ] `aria-hidden="true"` on all decorative icons
- [ ] Accessible icons (standalone without label text) have `aria-label` on the parent button
- [ ] Icon slug is kebab-case matching Phosphor icon name (e.g. `chart-line-up`, not `chartLineUp`)
- [ ] `iconType: 'phosphor'` set in menu config `additional` field
- [ ] Proxy configuration for `/cdn-assets` is properly set in Vite, Next.js, and/or Nginx depending on the project