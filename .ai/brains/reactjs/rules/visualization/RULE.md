| Name | Description |
|------|-------------|
| visualization | Constraints for ECharts and Mapbox usage. Enforces wrapper-only pattern, token-sourced colors, and env-based secrets. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Rule — Visualization (ECharts & Mapbox)

---

> **Navigation:** [← orchestra](../orchestra.md)


## ECharts Rules

### Mandatory

- **Always use `EChartWrapper`** — never import `echarts` directly in a page or feature component.
- **Never hardcode hex colors** in ECharts `option` — use `useChartTheme(mode)` or CSS variables from design tokens.
- The `mode` prop (`'light' | 'dark'`) must always come from the app's theme store (Zustand) — never derived locally.
- Register chart types only inside `EChartWrapper` — feature components must not call `echarts.use()`.
- All chart containers must be **responsive** — use `width="100%"` with an explicit `height`.
- Callers pass only **data + series config** in `option` — theme keys (`backgroundColor`, `textStyle`, `tooltip`, `legend`) are injected by the wrapper automatically.

### Forbidden

```tsx
// ❌ direct echarts usage in a feature component
import * as echarts from 'echarts'
const chart = echarts.init(el)
chart.setOption({ color: ['#0d5eba'] })

// ❌ hardcoded hex in option
const option = { series: [{ type: 'bar', itemStyle: { color: '#0d5eba' } }] }

// ✅ correct
import { EChartWrapper } from '@/components/wrappers/EChartWrapper'
<EChartWrapper option={option} mode={mode} height={320} />
```

---

## Mapbox Rules

### Mandatory

- **Always use `MapboxWrapper`** — never instantiate `mapboxgl.Map` directly in a page or feature component.
- Access token **must** come from `process.env.MAPBOX_ACCESS_TOKEN` — already set inside the wrapper, do not redeclare anywhere else.
- The `mode` prop must come from the app's theme store (Zustand) — never derived locally.
- `mapbox-gl/dist/mapbox-gl.css` is imported inside the wrapper only — do not import it in any other file.
- Custom layers and sources must be added via the `onLoad` callback — never imperatively outside of it.
- Use the forwarded `ref` (`MapboxWrapperRef`) for imperative calls (`flyTo`, `fitBounds`, etc.) — do not store the raw `mapboxgl.Map` in component state.

### Forbidden

```tsx
// ❌ direct instantiation in a feature component
import mapboxgl from 'mapbox-gl'
import 'mapbox-gl/dist/mapbox-gl.css'
mapboxgl.accessToken = 'pk.eyJ...'
new mapboxgl.Map({ container: ref.current })

// ❌ token hardcoded anywhere
mapboxgl.accessToken = 'pk.eyJ1IjoiY...'

// ✅ correct
import { MapboxWrapper } from '@/components/wrappers/MapboxWrapper'
<MapboxWrapper mode={mode} center={[106.82, -6.17]} onLoad={(map) => { /* layers here */ }} />
```

---

## Shared Rules

- Both wrappers receive `mode` from a single source of truth — Zustand theme store.
- Do not render charts or maps inside `Suspense` boundaries unless loading state is handled via the `loading` prop.
- Accessibility: provide a descriptive `aria-label` when the default `"chart"` / `"map"` label is insufficient.
- Do not re-theme charts or maps with inline styles outside the wrapper — extend the wrapper itself if new theme keys are needed.

## Quick Forbidden Summary

| Violation | Rule |
|-----------|------|
| `import * as echarts from 'echarts'` in feature file | Use `EChartWrapper` |
| `new mapboxgl.Map(...)` in feature file | Use `MapboxWrapper` |
| Hardcoded hex in chart option | Use design tokens via `useChartTheme` |
| `mapboxgl.accessToken = 'pk...'` outside wrapper | Env var only |
| `import 'mapbox-gl/dist/mapbox-gl.css'` outside wrapper | Wrapper handles it |
| `mode` derived locally per component | Use Zustand theme store |
