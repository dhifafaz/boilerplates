---
name: flutter-adding-custom-widget
description: Mandatory guide for creating reusable, non-input UI components. Use this skill WHENEVER you build AppBars, Cards, Loaders, or any custom UI element. You MUST strictly follow class-based architecture, mandatory file separation, and proper feature vs core scoping.
---

# Atomic UI & Custom Components

This skill ensures that every non-input UI element in the application is modular, high-performance, and perfectly scoped. We eliminate file bloating by enforcing a "One Class, One File" rule.

## Contents
- [Core Philosophy](#core-philosophy)
- [The "No Private Class" Rule](#the-no-private-class-rule)
- [Strict Scoping Strategy](#strict-scoping-strategy)
- [Directory & Naming Standards](#directory--naming-standards)
- [Implementation Rules](#implementation-rules)
- [Workflow: Adding a New Component](#workflow-adding-a-new-component)
- [Examples](#examples)

## Core Philosophy
- **Atomic Independence:** Every custom widget must be self-contained. It should rely on constructor parameters for data and never hardcode business logic.
- **Performance First:** Use `const` constructors whenever possible to reduce rebuild costs.
- **Clean Tree:** Maintain a clean and readable widget tree by avoiding deep nesting inside a single file.

## The "No Private Class" Rule
- **NO LOCAL EXTRACTED CLASSES:** IT IS STRICTLY FORBIDDEN to create private classes (e.g., `class _HeaderWidget extends StatelessWidget`) within the same file as another widget.
- **One Class, One File:** Every extracted widget MUST be moved to its own separate file. This prevents massive, unreadable files and ensures that every component is easily searchable and reusable.
- **No Private Suffixes:** Extracted widgets must be named using standard PascalCase without a leading underscore (`_`).

## Strict Scoping Strategy
Before creating a widget, you MUST determine its scope to place it in the correct directory:

1.  **Global Scope (Core):**
    * **Condition:** The widget is used in 2 or more different features (e.g., a custom Loading Spinner, specialized AppBar, or generic Empty State).
    * **Path:** `lib/core/widgets/[category-folder]/`.
2.  **Feature Scope (Local):**
    * **Condition:** The widget is highly specific and only used within ONE feature (e.g., a specific card for the "Order Detail" screen).
    * **Path:** `lib/features/[feature-name]/widgets/`.

## Directory & Naming Standards
- **Folder Naming:** Kebab-case (e.g., `skeleton-loading`, `order-status`).
- **File Naming:** Snake_case, prefixed with `custom_` if in core, or feature-prefixed if local.
- **Class Suffix:** Always use the `Widget` suffix (e.g., `ProductCardWidget`).

## Implementation Rules
1.  **Haram Function Widgets:** IT IS STRICTLY FORBIDDEN to use private helper functions to return UI (e.g., `Widget _buildItem()`). Use independent classes only.
2.  **HookWidget Priority:** If the component needs local state (e.g., animations, focus management), use `HookWidget`.
3.  **Theme-Driven:** NEVER hardcode colors or text sizes. Use `Theme.of(context)` or custom theme extensions.
4.  **Iconography:** Use `PhosphorIcons` exclusively for all custom components.

## Workflow: Adding a New Component
- [ ] **Step 1: Determine Scope.** Decide if it belongs in `core/widgets/` (Global) or `features/[name]/widgets/` (Local).
- [ ] **Step 2: Create File.** Use kebab-case for the category folder and snake_case for the file.
- [ ] **Step 3: Define Class.** Inherit from `StatelessWidget` or `HookWidget` with a mandatory `Widget` suffix.
- [ ] **Step 4: Extract Sub-components.** If the widget gets too complex, extract sub-parts into their own separate files (No private local classes).

## Examples

### 1. CORRECT: Scoped Feature Widget (Standalone File)
```dart
// lib/features/profile/widgets/profile_header_widget.dart
class ProfileHeaderWidget extends StatelessWidget {
  const ProfileHeaderWidget({super.key});

  @override
  Widget build(BuildContext context) {
    return Column(
      children: [
        // Content here...
      ],
    );
  }
}
```

### 2. CORRECT: Scoped Core Widget (Standalone File)
```dart
// lib/core/widgets/app-bar/custom_main_app_bar_widget.dart
class CustomMainAppBarWidget extends StatelessWidget implements PreferredSizeWidget {
  const CustomMainAppBarWidget({super.key});

  @override
  Size get preferredSize => const Size.fromHeight(kToolbarHeight);

  @override
  Widget build(BuildContext context) {
    return AppBar(
      title: const Text('SIPENA App'),
      leading: Icon(PhosphorIcons.regular.house),
    );
  }
}
```