| Name | Description |
|------|-------------|
| visualization | Implementation guide for ECharts and Mapbox wrappers. Covers basic usage, dark mode wiring, layer management, and imperative control. |

> **Navigation:** [← orchestra](../orchestra.md)

---

# Skill — Visualization (ECharts & Mapbox)

Read `rules/visualization/RULE.md` first — this skill assumes those constraints are known.

Wrapper source: `src/components/wrappers/`
- `EChartWrapper.tsx` — ECharts wrapper
- `MapboxWrapper.tsx` — Mapbox wrapper
- `useChartTheme.ts` — theme hook for ECharts

---

> **Navigation:** [← orchestra](../orchestra.md)


## ECharts

### Basic Chart

```tsx
import { EChartWrapper } from '@/components/wrappers/EChartWrapper'
import type { EChartsOption } from 'echarts'

const option: EChartsOption = {
  xAxis: { type: 'category', data: ['Mon', 'Tue', 'Wed'] },
  yAxis: { type: 'value' },
  series: [{ type: 'bar', data: [120, 200, 150] }],
}

<EChartWrapper option={option} mode={mode} height={320} />
```

### Wiring Mode from Zustand

```tsx
const mode = useThemeStore((s) => s.mode) // 'light' | 'dark'
<EChartWrapper option={option} mode={mode} height={320} />
```

### Loading State

```tsx
const { data, isLoading } = useQuery(...)

<EChartWrapper
  option={buildOption(data)}
  mode={mode}
  loading={isLoading}
  height={320}
/>
```

### Accessing the Chart Instance

```tsx
import { useRef } from 'react'
import type * as echarts from 'echarts'

const chartRef = useRef<echarts.ECharts | null>(null)

<EChartWrapper
  option={option}
  mode={mode}
  onChartReady={(instance) => { chartRef.current = instance }}
/>

// imperative usage
chartRef.current?.dispatchAction({ type: 'highlight', seriesIndex: 0 })
```

### Adding a New Chart Type

EChartWrapper uses the full native `echarts` bundle — all chart types (Funnel, Gauge, Heatmap, Sankey, etc.) are available without extra registration.

```tsx
// just use the type directly in option — no echarts.use() needed
const option: EChartsOption = {
  series: [{ type: 'gauge', data: [{ value: 50, name: 'Progress' }] }],
}
<EChartWrapper option={option} mode={mode} height={300} />
```

### Responsive Height

```tsx
<EChartWrapper option={option} mode={mode} height={400} width="100%" />
<EChartWrapper option={option} mode={mode} height="50vh" />
```

---

## Mapbox

### Basic Map

```tsx
import { MapboxWrapper } from '@/components/wrappers/MapboxWrapper'

<MapboxWrapper
  mode={mode}
  mapStyle="streets"
  center={[106.827, -6.175]}
  zoom={12}
  height={480}
/>
```

### Dark Mode Auto-Switch

```tsx
const mode = useThemeStore((s) => s.mode)

<MapboxWrapper
  mode={mode}
  mapStyle={mode === 'dark' ? 'dark' : 'streets'}
/>
```

### Markers with Popup

```tsx
<MapboxWrapper
  mode={mode}
  markers={[
    { lngLat: [106.827, -6.175], popup: '<b>HQ</b><br/>Jakarta Pusat' },
    { lngLat: [106.845, -6.211], color: '#ff6f00', popup: 'Branch Office' },
  ]}
/>
```

### Adding GeoJSON Layer via onLoad

```tsx
<MapboxWrapper
  mode={mode}
  onLoad={(map) => {
    map.addSource('zones', {
      type: 'geojson',
      data: '/api/zones.geojson',
    })
    map.addLayer({
      id: 'zones-fill',
      type: 'fill',
      source: 'zones',
      paint: {
        'fill-color': '#0d5eba',
        'fill-opacity': 0.3,
      },
    })
  }}
/>
```

### Imperative Control via Ref

```tsx
import { useRef } from 'react'
import type { MapboxWrapperRef } from '@/components/wrappers/MapboxWrapper'

const mapRef = useRef<MapboxWrapperRef>(null)

<MapboxWrapper ref={mapRef} mode={mode} />

// fly to location on user action
mapRef.current?.getMap()?.flyTo({
  center: [112.752, -7.257],
  zoom: 13,
  duration: 1500,
})
```

### Fit Bounds to Dataset

```tsx
import mapboxgl from 'mapbox-gl'

<MapboxWrapper
  mode={mode}
  onLoad={(map) => {
    const bounds = new mapboxgl.LngLatBounds()
    coordinates.forEach((c) => bounds.extend(c))
    map.fitBounds(bounds, { padding: 40 })
  }}
/>
```

### Click Event

```tsx
<MapboxWrapper
  mode={mode}
  onClick={(e) => {
    console.log('clicked at', e.lngLat)
  }}
/>
```

---

## Extending the Wrappers

When a new prop or capability is needed:

1. Add the prop to the `*Props` interface with a sensible default.
2. Handle it in its own `useEffect` — one effect per concern.
3. Update `rules/visualization/RULE.md` if the addition introduces a new constraint.
4. Update this skill file with a usage example.

Do not break existing prop contracts — all existing props must remain backward-compatible.
