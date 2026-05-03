---
description: Panduan UI/UX implementation — cara load design token web/mobile dari ./design/, apply ke kode, dan resolusi via Figma
---

# Skill: UI/UX Design System

## Design References

| Platform | Token File | Figma |
|----------|-----------|-------|
| Web | `./design/tokens-web.json` | Lihat `./design/README.md` untuk link Figma |
| Mobile | `./design/tokens-mobile.json` | Lihat `./design/README.md` untuk link Figma |

---

## Resolution Process (Sebelum Generate UI Apapun)

### Level 1 — Load Token yang Ada

1. Tentukan platform: **web** atau **mobile**
2. Load token file:
   - Web → `./design/tokens-web.json`
   - Mobile → `./design/tokens-mobile.json`
3. Extract colors, typography, spacing, border radius, shadows
4. Apply ke kode (lihat seksi Apply di bawah)

### Level 2 — Ekstrak dari Figma

Jika token kosong atau tidak lengkap:

1. Cek Figma links di `./design/README.md`
2. Ekstrak: color styles, text styles, spacing
3. Normalisasi ke format token standar — jangan kirim raw Figma JSON
4. Simpan ke token file yang sesuai
5. Jangan overwrite token yang sudah ada

### Level 3 — Block

Jika tidak ada token DAN tidak ada Figma link:
- **STOP** — jangan generate UI dengan warna/font arbitrary
- Minta user untuk provide design reference

---

## Web — Apply Token

### CSS Variables (`globals.css`)

Mapping dari `tokens-web.json` semantic tokens:

```css
:root {
  /* Background */
  --bg-primary: <tokens-web.json > background.primary>;
  --bg-secondary: <tokens-web.json > background.secondary>;

  /* Font */
  --text-primary: <tokens-web.json > font.primary>;
  --text-secondary: <tokens-web.json > font.secondary>;
  --text-disabled: <tokens-web.json > font.disabled>;

  /* Accent */
  --accent-primary: <tokens-web.json > accent.primary>;
  --accent-secondary: <tokens-web.json > accent.secondary>;

  /* State */
  --color-success: <tokens-web.json > state.success>;
  --color-error: <tokens-web.json > state.error>;
  --color-warning: <tokens-web.json > state.warning>;
  --color-info: <tokens-web.json > state.info>;

  /* Border */
  --border-primary: <tokens-web.json > border.primary>;
  --radius-sm: 4px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --radius-full: 360px;
}
```

### Tailwind Config (`tailwind.config.js`)

```js
module.exports = {
  theme: {
    extend: {
      colors: {
        'bg-primary': 'var(--bg-primary)',
        'bg-secondary': 'var(--bg-secondary)',
        'text-primary': 'var(--text-primary)',
        'text-secondary': 'var(--text-secondary)',
        'accent-primary': 'var(--accent-primary)',
        success: 'var(--color-success)',
        error: 'var(--color-error)',
        warning: 'var(--color-warning)',
        info: 'var(--color-info)',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      borderRadius: {
        sm: 'var(--radius-sm)',
        md: 'var(--radius-md)',
        lg: 'var(--radius-lg)',
        full: 'var(--radius-full)',
      },
    },
  },
}
```

### Typography Scale (dari tokens-web.json)

| Token | Size | Usage |
|-------|------|-------|
| Display | 60px | Hero sections |
| H1 | 44px | Page titles |
| H2 | 36px | Section titles |
| H3 | 30px | Card titles |
| H4 | 24px | Sub-section |
| H5 | 20px | Labels besar |
| H6 | 18px | Labels |
| p16 | 16px | Body text |
| p14 | 14px | Secondary text |
| p12 | 12px | Caption |
| L14 | 14px | Labels |
| L12 | 12px | Small labels |

Weights tersedia: Regular, Medium, SemiBold, Bold

---

## Mobile — Apply Token

Token file: `./design/tokens-mobile.json`

### Flutter Theme (`app_theme.dart`)

```dart
// Typography — Outfit untuk heading, Inter untuk body
static const headingFont = 'Outfit';
static const bodyFont = 'Inter';

// Spacing scale
static const spacing1 = 4.0;   // 0.25rem
static const spacing2 = 8.0;   // 0.5rem
static const spacing3 = 12.0;  // 0.75rem
static const spacing4 = 16.0;  // 1rem
static const spacing6 = 24.0;  // 1.5rem
static const spacing8 = 32.0;  // 2rem

// Font sizes
static const textXs = 12.0;
static const textSm = 14.0;
static const textBase = 16.0;
static const textLg = 18.0;
static const textXl = 20.0;
static const text2xl = 24.0;
```

