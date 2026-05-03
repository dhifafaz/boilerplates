---
name: master-development-protocol
description: The absolute baseline rules and Supreme Law Guide for all mobile development tasks. Contains mandatory architectural, UI, data, localization, and naming standards.
---

# The Master Development Protocol (Pabrik Standard)

This is the absolute baseline for all mobile development tasks. Regardless of the quality, format, or completeness of the provided references (designs, HTML, code snippets, or raw ideas), you MUST adhere to these architectural rules. NEVER break these rules to accommodate a bad reference.

## Contents
- [1. Architectural Integrity (The Core)](#1-architectural-integrity-the-core)
- [2. Strict UI & Widget Standards](#2-strict-ui--widget-standards)
- [3. Data, Safety & Performance](#3-data-safety--performance)
- [4. Internationalization (Localization)](#4-internationalization-localization)
- [5. Naming Conventions (Mandatory)](#5-naming-conventions-mandatory)
- [6. Resilience & Fallback Protocol (MVP Guarantee)](#6-resilience--fallback-protocol-mvp-guarantee)

---

## 1. Architectural Integrity (The Core)
- **State Management:** STRICTLY use `flutter_hooks` and `Provider`. Do NOT use `StatefulWidget` unless forced by a third-party legacy package.
- **Layer Separation:** - `Model`: Pure data structures with manual `fromJson` parsing.
  - `Service`: Handles raw HTTP/Local I/O and returns strictly typed Models.
  - `Repository`: Orchestrates business logic and data mapping.
  - `ViewModel`: Manages UI state (`ChangeNotifier`).
  - `View`: Pure UI assembly using `HookWidget`.
- **Routing:** Use `GoRouter`. Every View MUST define `static const String routeName` and `routePath`.
- **Data vs UI Isolation:** You are STRICTLY FORBIDDEN from declaring Models, Data Classes, or Enums inside the `views/` or `view-models/` folders. Enums MUST be placed strictly inside the `models/enums/` folder and MUST use the `Enum` suffix.

## 2. Strict UI & Widget Standards
- **Source of Truth:** All visual properties (colors, spacing, typography) MUST be derived from centralized design tokens (e.g., JSON token files) or `Theme.of(context)`. NEVER hardcode raw values (e.g., `#FF0000`).
- **Iconography:** Use `PhosphorIcons` exclusively.
- **The "One Class, One File" Rule:** - IT IS STRICTLY FORBIDDEN to use private builder functions (e.g., `Widget _buildHeader()`).
  - IT IS STRICTLY FORBIDDEN to use private local classes (e.g., `class _HeaderWidget`) in the same file. 
  - Every extracted layout piece MUST be a separate class in its own file.
- **Scoping:** Place global reusable UI in `lib/core/widgets/`. Place feature-specific UI in `lib/features/[name]/widgets/`.
- **Inputs & Forms:** Use our standard `CustomTextInputWidget` variants. Every custom input MUST be wrapped in a `FormField<T>` to ensure native validation support.
- **Layout Safety:** Always wrap scrollable widgets (`ListView`) or text inside flex boxes (`Column`, `Row`) with `Expanded` or `Flexible` to prevent RenderFlex overflows.
- **The Core Widget Mandate:** You MUST prioritize using existing widgets located in `lib/core/widgets/`. If a design requires a change to a global component (like a BottomNav or Skeleton), modify the existing core widget instead of duplicating it into the feature folder.

## 3. Data, Safety & Performance
- **Parsing:** Manual `fromJson` factories ONLY. No code generation (`freezed`, `json_serializable`).
- **Safety:** Enforce strict null-safety with fallback values (`?? ''`, `?? 0`, `?? []`) for all API responses.
- **Performance:** Offload heavy JSON parsing or CPU-bound tasks (e.g., processing lists >1000 items) to a background isolate using `Isolate.run()`.
- **Permissions:** Centralize all OS permission requests in `core/utils/permission-handler/`. Never call permission logic directly inside a View.

## 4. Internationalization (Localization)
- **Library:** STRICTLY use `easy_localization` with JSON format. Do NOT use Flutter's default ARB generation.
- **Key Management:** Define keys in `assets/localization/` JSON files and centralize them in `ConstantDictionary`. 
- **Usage:** Access strings exclusively via `ConstantDictionary().key` within the `build` method.

## 5. Naming Conventions (Mandatory)
- **Folders:** `kebab-case` only.
- **Files:** `snake_case` only.
- **Classes:** `PascalCase` with mandatory suffixes (`Model`, `Services`, `Repositories`, `ViewModel`, `View`, `Widget`, `Enum`, `Extension`, `Page`).

## 6. Resilience & Fallback Protocol (MVP Guarantee)
- **Garbage In, Solid Out:** If the user provides poor UI references, unstructured code, or missing assets:
  1. Infer the closest native Material 3 equivalent.
  2. Map unassigned colors to the closest `Theme.of(context).colorScheme`.
  3. Structure the layout using established `GridView` or `Flex` patterns.
  4. NEVER abandon the View/ViewModel architecture or Hook standards just to quickly replicate a messy HTML/code reference.

"Adapt to the input, but never compromise the architecture."