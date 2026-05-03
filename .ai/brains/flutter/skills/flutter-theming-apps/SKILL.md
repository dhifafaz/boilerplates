---
name: flutter-theming-apps
description: Mandatory guide for building, theming, and styling UI components using the Fusion Mobile Design System. This skill governs global theme configuration, token injection, and extension usage.
---

# 🎨 UI/UX & Theming Implementation Protocol

This skill ensures the application's UI remains 100% consistent with the **Fusion Mobile Design System**. We use a token-driven approach powered by custom extensions and automated color generation.

## 📑 Contents
- [📜 The Core UI Philosophy](#-the-core-ui-philosophy)
- [🛠️ Design Tokens & Extensions (CRITICAL)](#️-design-tokens--extensions-critical)
- [🏗️ Theme Configuration & Injection](#️-theme-configuration--injection)
- [🔄 Overriding Semantic Tokens (Before/After)](#-overriding-semantic-tokens-beforeafter)
- [🧩 Widget Implementation Strategy](#-widget-implementation-strategy)
- [💡 Code Examples (Icons & Semantic Tokens)](#-code-examples-icons--semantic-tokens)
- [⚡ Technical Constraints](#-technical-constraints)

---

## 📜 The Core UI Philosophy
1. **No Hardcoded Values:** ABSOLUTELY NO `Color(0xFF...)` or `fontSize: 16` in View files. Read from `context.colorScheme` or `context.textTheme`.
2. **Hooks Over StatefulWidgets:** Use `HookWidget` for all UI components to keep them lean and functional.
3. **Formatters belong to Extensions:** UI widgets render pixels; logic/formatting belongs to `core/utils/extensions/`.
4. **Design Catalog First:** Before coding, check `/.app_docs/design-system/atoms.html` for visual specs.

---

## 🛠️ Design Tokens & Extensions (CRITICAL)

You MUST use the following extensions to access our semantic tokens. Never use standard Material 3 properties if a custom extension exists.

### 1. Color Tokens (`ColorSchemeExtension`)
**Path:** `lib/core/themes/extensions/color_scheme_extension.dart`
Contains semantic mappings for background, borders, fonts, and states.
- **Background:** `colorScheme.backgroundColorPrimary`, `colorScheme.backgroundColorSecondary`.
- **Borders:** `colorScheme.borderColorPrimary`, `colorScheme.borderColorSecondary`.
- **States & Sentiments:** `colorScheme.successColorBase`, `colorScheme.dangerColorBase`, `colorScheme.sentimentPositiveBase`.

### 2. Typography Tokens (`TextStyleExtension`)
**Path:** `lib/core/themes/extensions/textstyle_extension.dart`
Use these to chain styles and colors efficiently.
- **Chaining:** `textTheme.bodyLarge.boldStyle`
- **Context Colors:** `textTheme.titleMedium.primary(context)` or `textTheme.bodySmall.outline(context)`.
- **Custom Colors:** `textTheme.bodyMedium?.dynamicColor(colorScheme.successColorBase)`.

---

## 🏗️ Theme Configuration & Injection

When setting up `MaterialApp` in `app.dart`, use the `ThemeConfig` tool for brand and typography injection.

### 1. Brand Color Injection
**DO NOT** manually calculate shades. Our `ColorVariant` tool handles this. Inject only the **Core Base Color** from `tokens-mobile.json`.
```dart
theme: ThemeConfig().setTheme(
  brightness: Brightness.light,
  primary: const Color(0xFF710EE9),   // Core Brand Color
  secondary: const Color(0xFF710EE9), 
  tertiary: const Color(0xFF710EE9),
  textTheme: GoogleFonts.lexendTextTheme(
    Typography.material2021().englishLike.merge(Typography.material2021().black),
  ),
),
```

### 2. Typography Standard
You MUST use the **GoogleFonts** package. Default font is `Lexend` unless the brief specifies otherwise.

---

## 🔄 Overriding Semantic Tokens (Before/After)

If the `tokens-mobile.json` requires a specific color for a state (e.g., a custom Neon Success color), **Override the extension getter**. Do NOT create new variables.

**BEFORE (Boilerplate Default):**
```dart
// color_scheme_extension.dart
Color get successColorBase => const Color(0xFF167C30);
```

**AFTER (Design Specific Override):**
```dart
// color_scheme_extension.dart
Color get successColorBase => const Color(0xFF05C46B); 
```

---

## 🧩 Widget Implementation Strategy

### Scenario A: Global Theme Overrides
If the design change applies to ALL standard components, update `core/themes/themes.dart`.

### Scenario B: Radical Custom Widgets
If the design is unique, build a custom widget in `views/widgets/`. NEVER hardcode colors.

---

## 💡 Code Examples (Icons & Semantic Tokens)

### 1. Using New Semantic Tokens (e.g., Danger, Sentiment, Emotions)
When building an alert or status badge, always access the specific semantic color from `ColorSchemeExtension` and format text with `TextStyleExtension`.

```dart
import 'package:flutter/material.dart';
import 'package:[project_name]/core/themes/extensions/color_scheme_extension.dart';
import 'package:[project_name]/core/themes/extensions/textstyle_extension.dart';

Widget buildDangerAlert(BuildContext context) {
  final colorScheme = Theme.of(context).colorScheme;
  final textTheme = Theme.of(context).textTheme;

  return Container(
    padding: const EdgeInsets.all(12),
    decoration: BoxDecoration(
      // Using custom semantic token from ColorSchemeExtension
      color: colorScheme.dangerColorLight,
      border: Border.all(color: colorScheme.dangerColorBase),
      borderRadius: BorderRadius.circular(8),
    ),
    child: Text(
      'Payment Failed',
      // Dynamic coloring using TextStyleExtension
      style: textTheme.bodyMedium?.dynamicColor(colorScheme.dangerColorBase)?.boldStyle,
    ),
  );
}
```

### 2. Using PhosphorIcons
You must import `phosphor_flutter`. Differentiate between `Regular` (outlined) and `Fill` (solid) based on active states.

```dart
import 'package:flutter/material.dart';
import 'package:phosphor_flutter/phosphor_flutter.dart';
import 'package:[project_name]/core/themes/extensions/color_scheme_extension.dart';

Widget buildActionIcons(BuildContext context, {required bool isFavorite}) {
  final colorScheme = Theme.of(context).colorScheme;

  return Row(
    children: [
      // Regular icon for standard actions
      Icon(
        PhosphorIconsRegular.shareNetwork, 
        color: colorScheme.fontColorSecondary,
      ),
      const SizedBox(width: 16),
      // Filled icon for active states, using specific semantic token
      Icon(
        isFavorite ? PhosphorIconsFill.heart : PhosphorIconsRegular.heart,
        color: isFavorite ? colorScheme.primaryBase : colorScheme.backgroundColorPrimary,
      ),
    ],
  );
}
```

---

## ⚡ Technical Constraints
- **Iconography:** Strictly use `PhosphorIcons` (`phosphor_flutter`).
- **State:** Strictly use `HookWidget`. `StatefulWidget` is forbidden.
- **Responsiveness:** Use `context.screenHeight` and `context.screenWidth` extensions for layout calculations.
